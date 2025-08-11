"""Contains unit tests for Tic Tac Toe internal/core/domains/configs/app.py module."""

from dataclasses import FrozenInstanceError, dataclass
from typing import Any, Final, Self

import pytest
from tic_tac_toe.internals.core.domains.configs.app import (
    AppContact,
    AppLicense,
    EmptyMixin,
    OnlyStrFieldsMixin,
)

type DictStr = dict[str, str]

ONLY_STR_ERROR_MSG: Final = "All fields must be of type 'str'."


class TestOnlyStrFieldsMixin:
    """Test cases for OnlyStrFieldsMixin functionality."""

    def test_post_init_with_all_str_fields(self: Self) -> None:
        """Test __post_init__ passes when all fields are strings (with empty values)."""

        @dataclass(frozen=True, slots=True)
        class TestClass(OnlyStrFieldsMixin):
            field1: str = ""
            field2: str = ""
            field3: str = ""

        # Should not raise any exception
        instance = TestClass("value1", "value2", "")

        assert instance.field1 == "value1"
        assert instance.field2 == "value2"
        assert instance.field3 == ""

    @pytest.mark.parametrize(
        "input_values",
        [
            ("value1", 42, "value3"),
            (False, "value2", 3.14),
            (True, "value2", "value3"),
            (None, "value2", 1),
        ],
    )
    def test_post_init_with_non_str_fields_raises_type_error(
        self: Self, input_values: tuple[Any, ...]
    ) -> None:
        """Test __post_init__ raises TypeError when non-str fields are present."""

        @dataclass(frozen=True, slots=True)
        class TestClass(OnlyStrFieldsMixin):
            field1: str = ""
            field2: str = ""
            field3: str = ""

        # Test with int
        with pytest.raises(TypeError, match=ONLY_STR_ERROR_MSG):
            TestClass(*input_values)

    def test_mixin_works_with_single_field(self: Self) -> None:
        """Test mixin works correctly with single field dataclass."""

        @dataclass(frozen=True, slots=True)
        class SingleFieldClass(OnlyStrFieldsMixin):
            single_field: str = ""

        # Valid string should work
        assert SingleFieldClass("test_value").single_field == "test_value"

        # Non-string should raise TypeError
        with pytest.raises(TypeError, match=ONLY_STR_ERROR_MSG):
            SingleFieldClass(42)  # pyright: ignore[reportArgumentType]

    def test_mixin_works_with_no_fields(self: Self) -> None:
        """Test mixin works correctly with no fields dataclass."""

        @dataclass(frozen=True, slots=True)
        class NoFieldClass(OnlyStrFieldsMixin):
            pass

        # Should work without any issues
        assert isinstance(NoFieldClass(), NoFieldClass)

    def test_mixin_inheritance_chain(self: Self) -> None:
        """Test that mixin works properly in inheritance chain."""

        @dataclass(frozen=True, slots=True)
        class BaseClass(OnlyStrFieldsMixin):
            base_field: str = ""

        @dataclass(frozen=True, slots=True)
        class DerivedClass(BaseClass):
            derived_field: str = ""

        # Valid fields should work
        instance = DerivedClass("base_value", "derived_value")

        assert instance.base_field == "base_value"
        assert instance.derived_field == "derived_value"

        # Non-string field should raise TypeError
        with pytest.raises(TypeError, match=ONLY_STR_ERROR_MSG):
            DerivedClass("base_value", 123)  # pyright: ignore[reportArgumentType]


class TestEmptyMixin:
    """Test cases for EmptyMixin functionality."""

    def test_is_empty_with_all_empty_fields(self: Self) -> None:
        """Test is_empty returns True when all fields are empty."""

        @dataclass(frozen=True, slots=True)
        class TestClass(EmptyMixin):
            field1: str = ""
            field2: str = ""
            field3: str = ""

        assert TestClass().is_empty() is True

    def test_is_empty_with_some_empty_fields(self: Self) -> None:
        """Test is_empty returns False when some fields are not empty."""

        @dataclass(frozen=True, slots=True)
        class TestClass(EmptyMixin):
            field1: str = ""
            field2: str = ""
            field3: str = ""

        assert TestClass("", "not_empty", "").is_empty() is False

    def test_is_empty_with_all_non_empty_fields(self: Self) -> None:
        """Test is_empty returns False when all fields are not empty."""

        @dataclass(frozen=True, slots=True)
        class TestClass(EmptyMixin):
            field1: str = ""
            field2: str = ""
            field3: str = ""

        assert TestClass("value1", "value2", "value3").is_empty() is False

    def test_is_empty_with_mixed_types(self: Self) -> None:
        """Test is_empty with different field types."""

        @dataclass(frozen=True, slots=True)
        class TestClass(EmptyMixin):
            str_field: str = ""
            int_field: int = 0
            bool_field: bool = False
            none_field: Any = None

        # All empty/truthy values
        assert TestClass("", 0, False, None).is_empty() is True  # noqa: FBT003

        # Some non-empty values
        assert TestClass("", 1, False, None).is_empty() is False  # noqa: FBT003

    def test_to_dict_or_none_when_empty(self: Self) -> None:
        """Test to_dict_or_none returns None when all fields are empty."""

        @dataclass(frozen=True, slots=True)
        class TestClass(EmptyMixin):
            field1: str = ""
            field2: str = ""
            field3: str = ""

        assert TestClass("", "", "").to_dict_or_none() is None

    def test_to_dict_or_none_when_not_empty(self: Self) -> None:
        """Test to_dict_or_none returns dictionary when fields are not empty."""
        expected: DictStr = {
            "field1": "value1",
            "field2": "value2",
            "field3": "value3",
        }

        @dataclass(frozen=True, slots=True)
        class TestClass(EmptyMixin):
            field1: str = ""
            field2: str = ""
            field3: str = ""

        assert TestClass("value1", "value2", "value3").to_dict_or_none() == expected

    def test_to_dict_or_none_partial_fields(self: Self) -> None:
        """Test to_dict_or_none with some empty and some non-empty fields."""
        expected: DictStr = {"field1": "", "field2": "value2", "field3": ""}

        @dataclass(frozen=True, slots=True)
        class TestClass(EmptyMixin):
            field1: str = ""
            field2: str = ""
            field3: str = ""

        assert TestClass("", "value2", "").to_dict_or_none() == expected


class TestAppContact:
    """Test cases for AppContact dataclass."""

    NAME: Final = "John Doe"
    URL: Final = "https://example.com"
    EMAIL: Final = "john@example.com"

    def test_app_contact_creation(self: Self) -> None:
        """Test AppContact can be created and test individual field access."""
        contact = AppContact(name=self.NAME, url=self.URL, email=self.EMAIL)

        assert contact.name == self.NAME
        assert contact.url == self.URL
        assert contact.email == self.EMAIL

    def test_app_contact_frozen(self: Self) -> None:
        """Test that AppContact is frozen and cannot be modified."""
        contact = AppContact(name=self.NAME, url=self.URL, email=self.EMAIL)

        with pytest.raises(FrozenInstanceError, match="cannot assign to field 'name'"):
            contact.name = "Jane Doe"  # pyright: ignore[reportAttributeAccessIssue]

    def test_app_contact_slots(self: Self) -> None:
        """Test that AppContact uses slots."""
        contact = AppContact(name=self.NAME, url=self.URL, email=self.EMAIL)

        # Should have __slots__ attribute
        assert hasattr(contact, "__slots__")
        assert "__dict__" not in dir(contact)  # Slots prevent __dict__ creation

    def test_app_contact_equality(self: Self) -> None:
        """Test AppContact equality comparison."""
        contact1 = AppContact(name=self.NAME, url=self.URL, email=self.EMAIL)
        contact2 = AppContact(name=self.NAME, url=self.URL, email=self.EMAIL)
        contact3 = AppContact(name=self.NAME, url=self.URL, email="jane@example.com")

        assert contact1 == contact2
        assert contact1 != contact3

    def test_app_contact_hash(self: Self) -> None:
        """Test AppContact can be hashed (since it's frozen)."""
        contact = AppContact(name=self.NAME, url=self.URL, email=self.EMAIL)

        # Should be hashable
        hash_value = hash(contact)
        assert isinstance(hash_value, int)

    def test_app_contact_repr(self: Self) -> None:
        """Test AppContact string representation."""
        contact = AppContact(name=self.NAME, url=self.URL, email=self.EMAIL)
        repr_str = repr(contact)

        assert AppContact.__name__ in repr_str
        assert f"name='{self.NAME}'" in repr_str
        assert f"url='{self.URL}'" in repr_str
        assert f"email='{self.EMAIL}'" in repr_str

    def test_app_contact_empty_fields_is_empty(self: Self) -> None:
        """Test AppContact is_empty method with empty fields."""
        contact = AppContact(name="", url="", email="")
        assert contact.is_empty() is True

    def test_app_contact_non_empty_fields_is_not_empty(self: Self) -> None:
        """Test AppContact is_empty method with non-empty fields."""
        contact = AppContact(name=self.NAME, url="", email="")
        assert contact.is_empty() is False

    def test_app_contact_to_dict_or_none_when_empty(self: Self) -> None:
        """Test AppContact to_dict_or_none returns None when all fields are empty."""
        contact = AppContact(name="", url="", email="")
        assert contact.to_dict_or_none() is None

    def test_app_contact_to_dict_or_none_when_not_empty(self: Self) -> None:
        """Test AppContact to_dict_or_none returns dict when fields are not empty."""
        expected: DictStr = {
            "name": self.NAME,
            "url": self.URL,
            "email": self.EMAIL,
        }

        contact = AppContact(name=self.NAME, url=self.URL, email=self.EMAIL)

        assert contact.to_dict_or_none() == expected


class TestAppLicense:
    """Test cases for AppLicense dataclass."""

    NAME: Final = "MIT License"
    URL: Final = "https://opensource.org/licenses/MIT"

    def test_app_license_creation(self: Self) -> None:
        """Test AppLicense can be created and test individual field access."""
        license_info = AppLicense(name=self.NAME, url=self.URL)

        assert license_info.name == self.NAME
        assert license_info.url == self.URL

    def test_app_license_frozen(self: Self) -> None:
        """Test that AppLicense is frozen and cannot be modified."""
        license_info = AppLicense(name=self.NAME, url=self.URL)

        with pytest.raises(FrozenInstanceError, match="cannot assign to field 'name'"):
            license_info.name = "Apache License"  # pyright: ignore[reportAttributeAccessIssue]

    def test_app_license_slots(self: Self) -> None:
        """Test that AppLicense uses slots."""
        license_info = AppLicense(name=self.NAME, url=self.URL)

        # Should have __slots__ attribute
        assert hasattr(license_info, "__slots__")
        assert "__dict__" not in dir(license_info)  # Slots prevent __dict__ creation

    def test_app_license_equality(self: Self) -> None:
        """Test AppLicense equality comparison."""
        license1 = AppLicense(name=self.NAME, url=self.URL)
        license2 = AppLicense(name=self.NAME, url=self.URL)
        license3 = AppLicense(
            name=self.NAME, url="https://apache.org/licenses/LICENSE-2.0"
        )

        assert license1 == license2
        assert license1 != license3

    def test_app_license_hash(self: Self) -> None:
        """Test AppLicense can be hashed (since it's frozen)."""
        license_info = AppLicense(name=self.NAME, url=self.URL)

        # Should be hashable
        hash_value = hash(license_info)
        assert isinstance(hash_value, int)

    def test_app_license_repr(self: Self) -> None:
        """Test AppLicense string representation."""
        license_info = AppLicense(name=self.NAME, url=self.URL)
        repr_str = repr(license_info)

        assert AppLicense.__name__ in repr_str
        assert f"name='{self.NAME}'" in repr_str
        assert f"url='{self.URL}'" in repr_str

    def test_app_license_empty_fields_is_empty(self: Self) -> None:
        """Test AppLicense is_empty method with empty fields."""
        license_info = AppLicense(name="", url="")
        assert license_info.is_empty() is True

    def test_app_license_non_empty_fields_is_not_empty(self: Self) -> None:
        """Test AppLicense is_empty method with non-empty fields."""
        license_info = AppLicense(name=self.NAME, url="")
        assert license_info.is_empty() is False

    def test_app_license_to_dict_or_none_when_empty(self: Self) -> None:
        """Test AppLicense to_dict_or_none returns None when all fields are empty."""
        license_info = AppLicense(name="", url="")
        assert license_info.to_dict_or_none() is None

    def test_app_license_to_dict_or_none_when_not_empty(self: Self) -> None:
        """Test AppLicense to_dict_or_none returns dict when fields are not empty."""
        expected: DictStr = {"name": self.NAME, "url": self.URL}
        license_info = AppLicense(name=self.NAME, url=self.URL)
        assert license_info.to_dict_or_none() == expected


# Edge cases and boundary tests
class TestEdgeCases:
    """Edge case tests."""

    def test_app_contact_with_none_values(self: Self) -> None:
        """Test AppContact with None values."""
        with pytest.raises(TypeError, match=ONLY_STR_ERROR_MSG):
            AppContact(name=None, url=None, email=None)  # pyright: ignore[reportArgumentType]

    def test_app_license_with_none_values(self: Self) -> None:
        """Test AppLicense with None values."""
        # This might not work due to type hints, but testing the concept
        with pytest.raises(TypeError, match=ONLY_STR_ERROR_MSG):
            AppLicense(name=None, url=None)  # pyright: ignore[reportArgumentType]

    def test_app_contact_special_empty_values(self: Self) -> None:
        """Test AppContact with special 'empty' string values."""
        contact = AppContact(name=" ", url="   ", email="\t\n")
        assert contact.is_empty() is False  # Spaces are not considered empty
        assert contact.to_dict_or_none() is not None

    def test_app_license_special_empty_values(self: Self) -> None:
        """Test AppLicense with special 'empty' string values."""
        license_info = AppLicense(name=" ", url="   ")
        assert license_info.is_empty() is False  # Spaces are not considered empty
        assert license_info.to_dict_or_none() is not None
