"""Tests for the concrete quantity and cost calculation functions."""

import unittest
from decimal import Decimal

from calculations import (
    arrival_interval_minutes,
    arrival_schedule,
    concrete_quantities,
    estimated_completion_time,
    final_truck_quantity,
    pour_duration_minutes,
    total_cost,
    truck_count,
    truck_loads,
)


class ConcreteQuantityTests(unittest.TestCase):
    def test_standard_pour_quantities_and_loads(self):
        inputs = {
            "length_ft": 40.0,
            "width_ft": 60.0,
            "thickness_in": 6.0,
            "waste_pct": 5.0,
            "truck_capacity_yd3": 10.0,
            "price_per_yd3": 165.0,
        }

        quantities = concrete_quantities(
            inputs["length_ft"],
            inputs["width_ft"],
            inputs["thickness_in"],
            inputs["waste_pct"],
        )

        self.assertEqual(quantities["area_ft2"], Decimal("2400"))
        self.assertEqual(
            quantities["volume_yd3"].quantize(Decimal("0.000001")),
            Decimal("44.444444"),
        )
        self.assertEqual(
            quantities["volume_with_waste_yd3"].quantize(Decimal("0.000001")),
            Decimal("46.666667"),
        )
        self.assertEqual(quantities["order_yd3"], Decimal("47.0"))
        self.assertEqual(
            truck_count(quantities["order_yd3"], inputs["truck_capacity_yd3"]),
            5,
        )
        self.assertEqual(
            truck_loads(quantities["order_yd3"], inputs["truck_capacity_yd3"]),
            [Decimal("10.0")] * 4 + [Decimal("7.0")],
        )
        self.assertEqual(
            final_truck_quantity(
                quantities["order_yd3"], inputs["truck_capacity_yd3"]
            ),
            Decimal("7.0"),
        )
        self.assertEqual(
            total_cost(quantities["order_yd3"], inputs["price_per_yd3"]),
            Decimal("7755.00"),
        )

    def test_small_pour_rounds_up_and_uses_one_partial_load(self):
        quantities = concrete_quantities(20.0, 20.0, 4.0, 0.0)

        self.assertEqual(quantities["area_ft2"], Decimal("400"))
        self.assertEqual(quantities["order_yd3"], Decimal("5.0"))
        self.assertEqual(truck_count(quantities["order_yd3"], 10.0), 1)
        self.assertEqual(truck_loads(quantities["order_yd3"], 10.0), [Decimal("5.0")])

    def test_capacity_case_keeps_partial_load_within_capacity(self):
        quantities = concrete_quantities(9.0, 9.0, 4.0, 0.0)
        loads = truck_loads(quantities["order_yd3"], 6.0)

        self.assertEqual(quantities["volume_yd3"], Decimal("1"))
        self.assertEqual(quantities["order_yd3"], Decimal("1.0"))
        self.assertEqual(loads, [Decimal("1.0")])
        self.assertLessEqual(loads[0], Decimal("6"))

    def test_waste_rounding_cases_and_exact_half_yard_boundary(self):
        cases = (
            (13.5, 10.0, 4.0, 0.0, Decimal("2.0")),
            (13.5, 10.0, 4.0, 25.0, Decimal("2.5")),
            (13.5, 10.0, 8.0, 5.0, Decimal("3.5")),
        )
        for length, width, thickness, waste, expected_order in cases:
            with self.subTest(thickness_in=thickness, waste_pct=waste):
                result = concrete_quantities(length, width, thickness, waste)
                self.assertEqual(result["order_yd3"], expected_order)

    def test_consistency_when_length_doubles(self):
        first = concrete_quantities(20.0, 20.0, 4.0, 10.0)
        doubled = concrete_quantities(40.0, 20.0, 4.0, 10.0)

        self.assertEqual(doubled["area_ft2"], Decimal("2") * first["area_ft2"])
        self.assertEqual(doubled["volume_yd3"], Decimal("2") * first["volume_yd3"])
        self.assertEqual(first["order_yd3"], Decimal("5.5"))
        self.assertEqual(doubled["order_yd3"], Decimal("11.0"))

    def test_exact_full_truck_order_does_not_add_an_empty_load(self):
        self.assertEqual(truck_count(Decimal("30"), Decimal("10")), 3)
        self.assertEqual(
            truck_loads(Decimal("30"), Decimal("10")),
            [Decimal("10")] * 3,
        )
        self.assertEqual(
            final_truck_quantity(Decimal("30"), Decimal("10")),
            Decimal("10"),
        )

    def test_cost_rounds_half_up_to_cents(self):
        self.assertEqual(total_cost(Decimal("5"), Decimal("10.005")), Decimal("50.03"))

    def test_spec_cost_case_uses_order_quantity(self):
        quantities = concrete_quantities(27.0, 10.0, 6.0, 0.0)

        self.assertEqual(quantities["volume_yd3"], Decimal("5"))
        self.assertEqual(quantities["order_yd3"], Decimal("5.0"))
        self.assertEqual(
            total_cost(quantities["order_yd3"], Decimal("10.005")),
            Decimal("50.03"),
        )

    def test_non_finite_values_and_invalid_truck_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            concrete_quantities(float("nan"), 10, 4, 0)
        with self.assertRaises(ValueError):
            total_cost(Decimal("1"), Decimal("Infinity"))
        with self.assertRaises(ValueError):
            truck_count(0, 10)
        with self.assertRaises(ValueError):
            truck_count(1, 0)


class TruckScheduleTests(unittest.TestCase):
    def test_standard_pour_schedule_and_durations(self):
        schedule = arrival_schedule("7:00 AM", 47, 10, 30)

        self.assertEqual(
            [(row["truck_number"], row["quantity"], row["arrival_time"])
             for row in schedule],
            [
                (1, Decimal("10"), "7:00 AM"),
                (2, Decimal("10"), "7:20 AM"),
                (3, Decimal("10"), "7:40 AM"),
                (4, Decimal("10"), "8:00 AM"),
                (5, Decimal("7"), "8:20 AM"),
            ],
        )
        self.assertEqual(schedule[-1]["unloading_duration_minutes"], Decimal("14"))
        self.assertEqual(schedule[-1]["unloading_completion_time"], "8:34 AM")
        self.assertEqual(arrival_interval_minutes(10, 30), Decimal("20"))
        self.assertEqual(pour_duration_minutes(47, 30), Decimal("94"))
        self.assertEqual(estimated_completion_time("7:00 AM", 47, 30), "8:34 AM")
        self.assertTrue(schedule[-1]["partial_load"])

    def test_under_capacity_pour_uses_one_partial_truck(self):
        schedule = arrival_schedule("7:00 AM", 5, 10, 30)

        self.assertEqual(len(schedule), 1)
        self.assertEqual(schedule[0]["quantity"], Decimal("5"))
        self.assertEqual(schedule[0]["unloading_duration_minutes"], Decimal("10"))
        self.assertEqual(schedule[0]["unloading_completion_time"], "7:10 AM")
        self.assertTrue(schedule[0]["partial_load"])

    def test_exact_full_trucks_have_no_partial_load(self):
        schedule = arrival_schedule("11:30 PM", 30, 10, 30)

        self.assertEqual(len(schedule), 3)
        self.assertEqual(
            [row["arrival_time"] for row in schedule],
            ["11:30 PM", "11:50 PM", "12:10 AM (+1 day)"],
        )
        self.assertTrue(all(not row["partial_load"] for row in schedule))
        self.assertEqual(
            estimated_completion_time("11:30 PM", 30, 30),
            "12:30 AM (+1 day)",
        )

    def test_fractional_duration_rounds_displayed_times_half_up(self):
        schedule = arrival_schedule("11:50 AM", 5, 7, 24)

        self.assertEqual(schedule[0]["unloading_duration_minutes"], Decimal("12.5"))
        self.assertEqual(schedule[0]["unloading_completion_time"], "12:03 PM")


if __name__ == "__main__":
    unittest.main()
