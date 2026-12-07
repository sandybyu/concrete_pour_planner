"""Tests for the concrete quantity and cost calculation functions."""

import unittest
from decimal import Decimal

from calculations import (
    INPUT_LABELS,
    InputError,
    arrival_interval_minutes,
    arrival_schedule,
    concrete_quantities,
    estimated_completion_time,
    final_truck_quantity,
    parse_number,
    parse_start_time,
    plan_pour,
    pour_duration_minutes,
    total_cost,
    truck_count,
    truck_loads,
    weather_message,
    weather_status,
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


class InputValidationAndWeatherTests(unittest.TestCase):
    valid_inputs = {
        "length_ft": 40.0,
        "width_ft": 60.0,
        "thickness_in": 6.0,
        "waste_pct": 5.0,
        "truck_capacity_yd3": 10.0,
        "placement_rate_yd3_hr": 30.0,
        "start_time": "7:00 AM",
        "temperature_f": 65.0,
        "price_per_yd3": 165.0,
    }

    def test_weather_thresholds(self):
        cold_message = weather_message(30)
        normal_message = weather_message(40)
        hot_message = weather_message(90)

        for temperature in (30, 39):
            with self.subTest(temperature_f=temperature):
                self.assertIn("Cold weather warning.", weather_message(temperature))
        for temperature in (40, 65, 89):
            with self.subTest(temperature_f=temperature):
                self.assertTrue(
                    weather_message(temperature).startswith("No temperature warning.")
                )
        for temperature in (90, 100):
            with self.subTest(temperature_f=temperature):
                self.assertIn("Hot weather warning.", weather_message(temperature))

        self.assertEqual(weather_status(30), "cold")
        self.assertEqual(weather_status(65), "normal")
        self.assertEqual(weather_status(100), "hot")
        self.assertIn("not a determination that a pour is safe", cold_message)
        self.assertIn("not a determination that a pour is safe", normal_message)
        self.assertIn("not a determination that a pour is safe", hot_message)

    def test_weather_rejects_temperature_outside_spec_range(self):
        for temperature in (-20.01, 120.01, float("nan"), float("inf")):
            with self.subTest(temperature_f=temperature):
                with self.assertRaises(InputError):
                    weather_message(temperature)

    def test_start_time_parsing_accepts_agreed_formats(self):
        self.assertEqual(parse_start_time("7:00 AM"), 420)
        self.assertEqual(parse_start_time("07:00 PM"), 1140)
        self.assertEqual(parse_start_time("7:00am"), 420)
        self.assertEqual(parse_start_time("12:00 AM"), 0)
        self.assertEqual(parse_start_time("12:00 PM"), 720)

    def test_invalid_start_times_raise_field_specific_input_error(self):
        for start_time in (
            "",
            "7:00",
            "19:00",
            "0:30 AM",
            "13:00 PM",
            "25:00 AM",
            "7:60 AM",
        ):
            with self.subTest(start_time=start_time):
                with self.assertRaises(InputError) as raised:
                    parse_start_time(start_time)
                self.assertEqual(
                    raised.exception.field_name,
                    INPUT_LABELS["start_time"],
                )

    def test_missing_and_blank_required_values_are_identified(self):
        for key, label in INPUT_LABELS.items():
            with self.subTest(missing=key):
                inputs = self.valid_inputs.copy()
                del inputs[key]
                with self.assertRaises(InputError) as raised:
                    plan_pour(inputs)
                self.assertEqual(raised.exception.field_name, label)

        for key, label in INPUT_LABELS.items():
            if key == "start_time":
                continue
            with self.subTest(blank=key):
                inputs = self.valid_inputs.copy()
                inputs[key] = "   "
                with self.assertRaises(InputError) as raised:
                    plan_pour(inputs)
                self.assertEqual(raised.exception.field_name, label)

    def test_invalid_and_non_finite_numbers_are_identified(self):
        numeric_keys = [key for key in INPUT_LABELS if key != "start_time"]
        for key in numeric_keys:
            for invalid in (
                "not-a-number",
                "NaN",
                "Infinity",
                "-Infinity",
                "1e999",
            ):
                with self.subTest(field=key, value=invalid):
                    inputs = self.valid_inputs.copy()
                    inputs[key] = invalid
                    with self.assertRaises(InputError) as raised:
                        plan_pour(inputs)
                    self.assertEqual(
                        raised.exception.field_name,
                        INPUT_LABELS[key],
                    )

    def test_all_spec_range_violations_are_rejected(self):
        invalid_values = {
            "length_ft": (0, -1, 1000.1),
            "width_ft": (0, -1, 1000.1),
            "thickness_in": (0, -1, 48.1),
            "waste_pct": (-1, 26),
            "truck_capacity_yd3": (0, -1, 15.1),
            "placement_rate_yd3_hr": (0, -1, 200.1),
            "temperature_f": (-21, 121),
            "price_per_yd3": (0, -1, 1000.01),
        }
        for key, values in invalid_values.items():
            for invalid in values:
                with self.subTest(field=key, value=invalid):
                    inputs = self.valid_inputs.copy()
                    inputs[key] = invalid
                    with self.assertRaises(InputError) as raised:
                        plan_pour(inputs)
                    self.assertEqual(
                        raised.exception.field_name,
                        INPUT_LABELS[key],
                    )

    def test_spec_disallowed_numeric_symbols_are_rejected(self):
        symbol_inputs = {
            "length_ft": "1,000",
            "waste_pct": "10%",
            "price_per_yd3": "$165",
        }
        for key, invalid in symbol_inputs.items():
            with self.subTest(field=key, value=invalid):
                inputs = self.valid_inputs.copy()
                inputs[key] = invalid
                with self.assertRaises(InputError) as raised:
                    plan_pour(inputs)
                self.assertEqual(
                    raised.exception.field_name,
                    INPUT_LABELS[key],
                )
                if key == "waste_pct":
                    self.assertEqual(
                        raised.exception.message,
                        "Please enter the waste percentage as a number "
                        "without the % symbol (example: 10).",
                    )
                elif key == "price_per_yd3":
                    self.assertEqual(
                        raised.exception.message,
                        "Please enter the concrete price as a number "
                        "without the $ symbol (example: 165).",
                    )

    def test_spec_range_endpoints_and_negative_temperature_are_valid(self):
        endpoint_values = (
            ("1000", 0, 1000, False),
            ("48", 0, 48, False),
            ("0", 0, 25, True),
            ("25", 0, 25, True),
            ("15", 0, 15, False),
            ("200", 0, 200, False),
            ("-20", -20, 120, True),
            ("120", -20, 120, True),
            ("1000", 0, 1000, False),
        )
        for value, minimum, maximum, allow_minimum in endpoint_values:
            with self.subTest(value=value, minimum=minimum, maximum=maximum):
                self.assertEqual(
                    parse_number(
                        value,
                        "Test field",
                        minimum,
                        maximum,
                        allow_minimum,
                    ),
                    Decimal(value),
                )

        inputs = self.valid_inputs.copy()
        inputs["temperature_f"] = -20
        self.assertIn("Cold weather warning.", plan_pour(inputs)["weather_message"])

    def test_plan_pour_returns_results_view_keys_and_schedule_rows(self):
        results = plan_pour(self.valid_inputs)

        self.assertEqual(results["area_ft2"], Decimal("2400"))
        self.assertEqual(results["truck_count"], 5)
        self.assertEqual(results["final_truck_quantity_yd3"], Decimal("7"))
        self.assertEqual(results["arrival_interval"], Decimal("20"))
        self.assertEqual(results["pour_duration"], Decimal("94"))
        self.assertEqual(results["completion_time"], "8:34 AM")
        self.assertEqual(results["weather_status"], "normal")
        self.assertEqual(results["cost"], Decimal("7755.00"))
        self.assertEqual(results["schedule"][0]["truck_number"], 1)
        self.assertEqual(results["schedule"][0]["quantity"], Decimal("10"))
        self.assertEqual(results["schedule"][0]["arrival_time"], "7:00 AM")

    def test_plan_pour_with_current_app_default_inputs(self):
        inputs = {
            "length_ft": "40",
            "width_ft": "30",
            "thickness_in": "4",
            "waste_pct": "10",
            "truck_capacity_yd3": "10",
            "placement_rate_yd3_hr": "30",
            "start_time": "7:00 AM",
            "temperature_f": "75",
            "price_per_yd3": "165",
        }

        results = plan_pour(inputs)

        self.assertEqual(results["area_ft2"], Decimal("1200"))
        self.assertEqual(results["order_yd3"], Decimal("16.5"))
        self.assertEqual(results["truck_count"], 2)
        self.assertEqual(results["final_truck_quantity_yd3"], Decimal("6.5"))
        self.assertEqual(results["arrival_interval"], Decimal("20"))
        self.assertEqual(results["pour_duration"], Decimal("33"))
        self.assertEqual(results["completion_time"], "7:33 AM")
        self.assertEqual(results["cost"], Decimal("2722.50"))
        self.assertEqual(results["weather_status"], "normal")
        self.assertEqual(
            results["schedule"],
            [
                {
                    "truck_number": 1,
                    "quantity": Decimal("10"),
                    "arrival_time": "7:00 AM",
                    "unloading_duration_minutes": Decimal("20"),
                    "unloading_completion_time": "7:20 AM",
                    "partial_load": False,
                },
                {
                    "truck_number": 2,
                    "quantity": Decimal("6.5"),
                    "arrival_time": "7:20 AM",
                    "unloading_duration_minutes": Decimal("13"),
                    "unloading_completion_time": "7:33 AM",
                    "partial_load": True,
                },
            ],
        )

    def test_invalid_input_container_raises_readable_error(self):
        with self.assertRaises(InputError) as raised:
            plan_pour(None)
        self.assertEqual(str(raised.exception), "Inputs: Provide a dictionary of input values.")


class FullPlanValidationTests(unittest.TestCase):
    @staticmethod
    def inputs(**overrides):
        values = {
            "length_ft": "40",
            "width_ft": "60",
            "thickness_in": "6",
            "waste_pct": "5",
            "truck_capacity_yd3": "10",
            "placement_rate_yd3_hr": "30",
            "start_time": "7:00 AM",
            "temperature_f": "65",
            "price_per_yd3": "165",
        }
        values.update(overrides)
        return values

    def test_standard_pour_through_public_function(self):
        results = plan_pour(self.inputs())

        self.assertEqual(results["area_ft2"], Decimal("2400"))
        self.assertEqual(
            results["volume_yd3"].quantize(Decimal("0.000001")),
            Decimal("44.444444"),
        )
        self.assertEqual(
            results["volume_with_waste_yd3"].quantize(Decimal("0.000001")),
            Decimal("46.666667"),
        )
        self.assertEqual(results["order_yd3"], Decimal("47"))
        self.assertEqual(results["truck_count"], 5)
        self.assertEqual(
            [row["quantity"] for row in results["schedule"]],
            [Decimal("10")] * 4 + [Decimal("7")],
        )
        self.assertEqual(
            [row["arrival_time"] for row in results["schedule"]],
            ["7:00 AM", "7:20 AM", "7:40 AM", "8:00 AM", "8:20 AM"],
        )
        self.assertEqual(results["pour_duration"], Decimal("94"))
        self.assertEqual(results["completion_time"], "8:34 AM")
        self.assertEqual(results["cost"], Decimal("7755.00"))

    def test_small_pour_is_one_partial_load(self):
        results = plan_pour(self.inputs(
            length_ft="20",
            width_ft="20",
            thickness_in="4",
            waste_pct="0",
        ))

        self.assertEqual(results["order_yd3"], Decimal("5"))
        self.assertEqual(results["truck_count"], 1)
        self.assertEqual(results["final_truck_quantity_yd3"], Decimal("5"))
        self.assertTrue(results["schedule"][0]["partial_load"])

    def test_exact_full_truckload_order(self):
        results = plan_pour(self.inputs(
            length_ft="30",
            width_ft="54",
            thickness_in="6",
            waste_pct="0",
        ))

        self.assertEqual(results["order_yd3"], Decimal("30"))
        self.assertEqual(results["truck_count"], 3)
        self.assertEqual(results["final_truck_quantity_yd3"], Decimal("10"))
        self.assertTrue(all(not row["partial_load"] for row in results["schedule"]))

    def test_zero_waste_order_rounding(self):
        results = plan_pour(self.inputs(
            length_ft="13.5",
            width_ft="10",
            thickness_in="4",
            waste_pct="0",
        ))

        self.assertEqual(results["volume_yd3"], Decimal("1.666666666666666666666666667"))
        self.assertEqual(results["volume_with_waste_yd3"], results["volume_yd3"])
        self.assertEqual(results["order_yd3"], Decimal("2"))

    def test_partial_final_load(self):
        results = plan_pour(self.inputs())

        self.assertEqual(results["schedule"][-1]["quantity"], Decimal("7"))
        self.assertTrue(results["schedule"][-1]["partial_load"])
        self.assertEqual(results["final_truck_quantity_yd3"], Decimal("7"))

    def test_overnight_schedule(self):
        results = plan_pour(self.inputs(
            length_ft="30",
            width_ft="54",
            thickness_in="6",
            waste_pct="0",
            start_time="11:30 PM",
        ))

        self.assertEqual(
            [row["arrival_time"] for row in results["schedule"]],
            ["11:30 PM", "11:50 PM", "12:10 AM (+1 day)"],
        )
        self.assertEqual(results["completion_time"], "12:30 AM (+1 day)")

    def test_hot_weather_warning(self):
        results = plan_pour(self.inputs(temperature_f="90"))

        self.assertEqual(results["weather_status"], "hot")
        self.assertIn("Hot weather warning.", results["weather_message"])

    def test_cold_weather_warning(self):
        results = plan_pour(self.inputs(temperature_f="30"))

        self.assertEqual(results["weather_status"], "cold")
        self.assertIn("Cold weather warning.", results["weather_message"])

    def test_temperature_boundary_values(self):
        expected_statuses = {
            "-20": "cold",
            "30": "cold",
            "39": "cold",
            "40": "normal",
            "65": "normal",
            "89": "normal",
            "90": "hot",
            "100": "hot",
            "120": "hot",
        }
        for temperature, expected in expected_statuses.items():
            with self.subTest(temperature_f=temperature):
                result = plan_pour(self.inputs(temperature_f=temperature))
                self.assertEqual(result["weather_status"], expected)

    def test_material_cost_rounds_half_up(self):
        results = plan_pour(self.inputs(
            length_ft="27",
            width_ft="10",
            thickness_in="6",
            waste_pct="0",
            price_per_yd3="10.005",
        ))

        self.assertEqual(results["order_yd3"], Decimal("5"))
        self.assertEqual(results["cost"], Decimal("50.03"))

    def test_invalid_input_rejected_by_public_function(self):
        with self.assertRaises(InputError) as raised:
            plan_pour(self.inputs(truck_capacity_yd3="0"))

        self.assertEqual(raised.exception.field_name, INPUT_LABELS["truck_capacity_yd3"])
        for start_time in ("25:00 AM", "7:60 AM", "7:00", "19:00"):
            with self.subTest(start_time=start_time):
                with self.assertRaises(InputError) as raised:
                    plan_pour(self.inputs(start_time=start_time))
                self.assertEqual(
                    raised.exception.field_name,
                    INPUT_LABELS["start_time"],
                )

    def test_waste_rounding_cases_through_public_function(self):
        cases = (
            ("4", "0", Decimal("2")),
            ("4", "25", Decimal("2.5")),
            ("8", "5", Decimal("3.5")),
        )
        for thickness, waste, expected_order in cases:
            with self.subTest(thickness_in=thickness, waste_pct=waste):
                result = plan_pour(self.inputs(
                    length_ft="13.5",
                    width_ft="10",
                    thickness_in=thickness,
                    waste_pct=waste,
                ))
                self.assertEqual(result["order_yd3"], expected_order)

    def test_capacity_partial_load_through_public_function(self):
        result = plan_pour(self.inputs(
            length_ft="9",
            width_ft="9",
            thickness_in="4",
            waste_pct="0",
            truck_capacity_yd3="6",
            start_time="8:00 AM",
        ))

        self.assertEqual(result["volume_yd3"], Decimal("1"))
        self.assertEqual(result["order_yd3"], Decimal("1"))
        self.assertEqual(result["schedule"][0]["quantity"], Decimal("1"))
        self.assertTrue(result["schedule"][0]["partial_load"])

    def test_fractional_schedule_times_through_public_function(self):
        result = plan_pour(self.inputs(
            length_ft="20",
            width_ft="20",
            thickness_in="4",
            waste_pct="0",
            truck_capacity_yd3="7",
            placement_rate_yd3_hr="24",
            start_time="11:50 AM",
        ))

        self.assertEqual(result["arrival_interval"], Decimal("17.5"))
        self.assertEqual(result["pour_duration"], Decimal("12.5"))
        self.assertEqual(result["schedule"][0]["arrival_time"], "11:50 AM")
        self.assertEqual(result["completion_time"], "12:03 PM")

    def test_valid_spec_start_formats_through_public_function(self):
        for start_time, expected_arrival, expected_completion in (
            ("12:00 AM", "12:00 AM", "12:10 AM"),
            ("12:00 PM", "12:00 PM", "12:10 PM"),
            ("12:30 AM", "12:30 AM", "12:40 AM"),
            ("7:00am", "7:00 AM", "7:10 AM"),
            ("07:00 AM", "7:00 AM", "7:10 AM"),
            ("7:00 Am", "7:00 AM", "7:10 AM"),
        ):
            with self.subTest(start_time=start_time):
                result = plan_pour(self.inputs(
                    length_ft="20",
                    width_ft="20",
                    thickness_in="4",
                    waste_pct="0",
                    start_time=start_time,
                ))
                self.assertEqual(result["schedule"][0]["arrival_time"], expected_arrival)
                self.assertEqual(result["completion_time"], expected_completion)

    def test_doubling_length_doubles_unrounded_volume(self):
        first = plan_pour(self.inputs(length_ft="20", width_ft="20", waste_pct="10"))
        doubled = plan_pour(self.inputs(length_ft="40", width_ft="20", waste_pct="10"))

        self.assertEqual(doubled["volume_yd3"], first["volume_yd3"] * Decimal("2"))

    def test_truck_quantities_sum_to_order(self):
        results = plan_pour(self.inputs())

        self.assertEqual(
            sum(row["quantity"] for row in results["schedule"]),
            results["order_yd3"],
        )

    def test_final_truck_completion_matches_overall_pour_completion(self):
        results = plan_pour(self.inputs())

        self.assertEqual(
            results["schedule"][-1]["unloading_completion_time"],
            results["completion_time"],
        )

    def test_current_application_defaults(self):
        results = plan_pour(self.inputs(
            length_ft="40",
            width_ft="30",
            thickness_in="4",
            waste_pct="10",
            truck_capacity_yd3="10",
            placement_rate_yd3_hr="30",
            start_time="7:00 AM",
            temperature_f="75",
            price_per_yd3="165",
        ))

        self.assertEqual(results["area_ft2"], Decimal("1200"))
        self.assertEqual(
            results["volume_yd3"].quantize(Decimal("0.000001")),
            Decimal("14.814815"),
        )
        self.assertEqual(
            results["volume_with_waste_yd3"].quantize(Decimal("0.000001")),
            Decimal("16.296296"),
        )
        self.assertEqual(results["order_yd3"], Decimal("16.5"))
        self.assertEqual(results["truck_count"], 2)
        self.assertEqual(
            [row["quantity"] for row in results["schedule"]],
            [Decimal("10"), Decimal("6.5")],
        )
        self.assertEqual(results["arrival_interval"], Decimal("20"))
        self.assertEqual(
            [row["arrival_time"] for row in results["schedule"]],
            ["7:00 AM", "7:20 AM"],
        )
        self.assertEqual(results["pour_duration"], Decimal("33"))
        self.assertEqual(results["completion_time"], "7:33 AM")
        self.assertEqual(results["cost"], Decimal("2722.50"))
        self.assertEqual(results["weather_status"], "normal")
        self.assertTrue(results["weather_message"].startswith("No temperature warning."))


if __name__ == "__main__":
    unittest.main()
