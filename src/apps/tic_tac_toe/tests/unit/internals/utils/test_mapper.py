"""Contains the unit tests for the src/internals/utils/mapper.py module."""

from typing import Self

import pytest
from tic_tac_toe.internals.utils.mapper import (
    Number,
    map_to_positive_int,
    validate_positive_number,
)


class TestMapToPositiveInt:
    """Test cases for map_to_positive_int function."""

    @pytest.mark.parametrize(
        ("valid_input", "expected_output"),
        [
            ("1", 1),
            ("42", 42),
            ("999", 999),
            ("1000000", 1000000),
        ],
    )
    def test_valid_positive_integers(
        self: Self, *, valid_input: str, expected_output: int
    ) -> None:
        """Test that valid positive integers are correctly converted."""
        assert map_to_positive_int(valid_input) == expected_output

    @pytest.mark.parametrize(
        ("valid_input", "expected_output"),
        [
            ("01", 1),
            ("007", 7),
            ("00042", 42),
        ],
    )
    def test_valid_positive_integers_with_leading_zeros(
        self: Self, *, valid_input: str, expected_output: int
    ) -> None:
        """Test that positive integers with leading zeros are correctly converted."""
        assert map_to_positive_int(valid_input) == expected_output

    @pytest.mark.parametrize("zero_input", ["0", "00", "000"])
    def test_zero_raises_value_error(self: Self, *, zero_input: str) -> None:
        """Test that zero raises ValueError."""
        with pytest.raises(
            ValueError, match="Expected a positive integer, got: 0"
        ) as exc_info:
            map_to_positive_int(zero_input)

        assert "Expected a positive number, got: 0" in str(exc_info.value.__cause__)

    @pytest.mark.parametrize("negative_input", ["-1", "-42", "-999"])
    def test_negative_integers_raise_value_error(
        self: Self, *, negative_input: str
    ) -> None:
        """Test that negative integers raise ValueError."""
        with pytest.raises(
            ValueError, match=f"Expected a positive integer, got: {negative_input}"
        ) as exc_info:
            map_to_positive_int(negative_input)

        assert f"Expected a positive number, got: {negative_input}" in str(
            exc_info.value.__cause__
        )

    @pytest.mark.parametrize(
        "non_numeric_input",
        ["abc", "hello", "123abc", "abc123", "", " ", "1.e5", "a3.14"],
    )
    def test_non_numeric_strings_raise_value_error(
        self: Self, *, non_numeric_input: str
    ) -> None:
        """Test that non-numeric strings raise ValueError."""
        with pytest.raises(
            ValueError, match=f"Expected a positive integer, got: {non_numeric_input}"
        ):
            map_to_positive_int(non_numeric_input)

    @pytest.mark.parametrize("float_input", ["1.0", "42.5", "3.14159", "-1.5"])
    def test_float_strings_raise_value_error(self: Self, *, float_input: str) -> None:
        """Test that float strings raise ValueError (since we want integers only)."""
        with pytest.raises(
            ValueError, match=f"Expected a positive integer, got: {float_input}"
        ):
            map_to_positive_int(float_input)

    @pytest.mark.parametrize(
        ("large_input", "expected_output"),
        [
            ("999999999999999999", 999999999999999999),
            ("1000000000000000000000000", 1000000000000000000000000),
        ],
    )
    def test_large_numbers(self: Self, *, large_input: str, expected_output: int) -> None:
        """Test that large positive integers work correctly."""
        assert map_to_positive_int(large_input) == expected_output


class TestValidatePositiveNumber:
    """Test cases for validate_positive_number function."""

    @pytest.mark.parametrize("valid_input", [1, 42, 999, 1000000])
    def test_valid_positive_integers(self: Self, *, valid_input: int) -> None:
        """Test that valid positive integers pass validation."""
        validate_positive_number(valid_input)

    @pytest.mark.parametrize("valid_input", [1.0, 3.14, 0.1, 999.999])
    def test_valid_positive_floats(self: Self, *, valid_input: float) -> None:
        """Test that valid positive floats pass validation."""
        validate_positive_number(valid_input)

    @pytest.mark.parametrize("zero_number", [0, 0.0])
    def test_zero_raises_value_error(self: Self, *, zero_number: Number) -> None:
        """Test that zero raises ValueError."""
        with pytest.raises(
            ValueError, match=f"Expected a positive number, got: {zero_number}"
        ):
            validate_positive_number(zero_number)

    @pytest.mark.parametrize("negative_int", [-1, -42, -999, -1000000])
    def test_negative_integers_raise_value_error(
        self: Self, *, negative_int: int
    ) -> None:
        """Test that negative integers raise ValueError."""
        with pytest.raises(
            ValueError, match=f"Expected a positive number, got: {negative_int}"
        ):
            validate_positive_number(negative_int)

    @pytest.mark.parametrize("negative_float", [-1.0, -3.14, -0.1, -999.999])
    def test_negative_floats_raise_value_error(
        self: Self, *, negative_float: float
    ) -> None:
        """Test that negative floats raise ValueError."""
        with pytest.raises(
            ValueError, match=f"Expected a positive number, got: {negative_float}"
        ):
            validate_positive_number(negative_float)

    @pytest.mark.parametrize(
        "large_positive_number",
        [999999999999999999, 1000000000000000000000000, 3.141592653589793131231313],
    )
    def test_large_positive_numbers(self: Self, *, large_positive_number: Number) -> None:
        """Test that large positive numbers pass validation."""
        validate_positive_number(large_positive_number)


# Edge cases and boundary tests
class TestEdgeCases:
    """Edge case tests."""

    def test_boundary_values(self: Self) -> None:
        """Test boundary values around zero."""
        # Inf > 0 (should pass)
        validate_positive_number(float("inf"))

        # Just above zero (should pass)
        validate_positive_number(0.0000000000001)

        # Just below zero (should fail)
        float_below_zero = -0.0000000000001
        with pytest.raises(
            ValueError, match=f"Expected a positive number, got: {float_below_zero}"
        ):
            validate_positive_number(float_below_zero)

    @pytest.mark.parametrize(
        ("str_with_spaces", "expected_output"), [(" 1", 1), (" 42", 42), (" 999", 999)]
    )
    def test_string_with_whitespace(
        self: Self, *, str_with_spaces: str, expected_output: int
    ) -> None:
        """Test strings with leading/trailing whitespace."""
        assert map_to_positive_int(str_with_spaces) == expected_output

    @pytest.mark.parametrize("special_float", [float("-inf"), float("nan")])
    def test_special_float_values(self: Self, *, special_float: float) -> None:
        """Test special float values."""
        # These should raise ValueError since they're not positive numbers > 0
        with pytest.raises(
            ValueError, match=f"Expected a positive number, got: {special_float}"
        ):
            validate_positive_number(special_float)

    def test_very_large_numbers(self: Self) -> None:
        """Test very large numbers that might cause overflow issues."""
        large_number = "9" * 1000  # Very large number string
        result = map_to_positive_int(large_number)
        assert str(result) == large_number.lstrip("0") or (large_number == "0" * 1000)
