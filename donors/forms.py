from django import forms
from accounts.locations import get_india_locations
from .models import Donor


def location_widget(level, placeholder):
    return forms.Select(
        attrs={
            "data-location-level": level,
            "data-placeholder": placeholder,
        }
    )


def add_existing_choice(choices, value, instance_value):
    if value and value == instance_value and value not in {choice[0] for choice in choices}:
        choices.append((value, f"{value} (saved location)"))


class DonorForm(forms.ModelForm):
    state = forms.ChoiceField(
        choices=(),
        widget=location_widget("state", "Select state / union territory"),
    )
    district = forms.ChoiceField(
        choices=(),
        widget=location_widget("district", "Select district"),
    )
    city = forms.ChoiceField(
        choices=(),
        widget=location_widget("city", "Select city"),
    )
    other_city = forms.CharField(
        required=False,
        label="City name",
        widget=forms.TextInput(attrs={"autocomplete": "address-level2"}),
    )

    class Meta:
        model = Donor
        fields = (
            "full_name", "age", "gender", "blood_group", "phone", "email",
            "state", "district", "city", "address", "availability",
        )
        widgets = {
            "address": forms.Textarea(attrs={"rows": 3}),
            "availability": forms.CheckboxInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        locations = get_india_locations()
        state = self.location_value("state")
        district = self.location_value("district")
        city = self.location_value("city")

        state_choices = [("", "Select state / union territory")]
        state_choices.extend((name, name) for name in locations["states"])
        add_existing_choice(state_choices, state, getattr(self.instance, "state", ""))
        self.fields["state"].choices = state_choices

        district_names = locations["districts"].get(state, [])
        district_choices = [("", "Select district")]
        district_choices.extend((name, name) for name in district_names)
        existing_district = getattr(self.instance, "district", "") if state == getattr(self.instance, "state", "") else ""
        add_existing_choice(district_choices, district, existing_district)
        self.fields["district"].choices = district_choices

        city_names = locations["cities"].get(state, {}).get(district, [])
        city_choices = [("", "Select city")]
        city_choices.extend((name, name) for name in city_names)
        city_choices.append(("__other__", "My city is not listed"))
        existing_city = getattr(self.instance, "city", "") if (
            state == getattr(self.instance, "state", "")
            and district == getattr(self.instance, "district", "")
        ) else ""
        add_existing_choice(city_choices, city, existing_city)
        self.fields["city"].choices = city_choices

    def location_value(self, field_name):
        if self.is_bound:
            return self.data.get(self.add_prefix(field_name), "")
        return self.initial.get(field_name, getattr(self.instance, field_name, ""))

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get("city") == "__other__":
            city_name = cleaned_data.get("other_city", "").strip()
            if not city_name:
                self.add_error("other_city", "Enter your city name.")
            else:
                cleaned_data["city"] = city_name
        return cleaned_data

    def clean_age(self):
        age = self.cleaned_data["age"]
        if age < 18 or age > 65:
            raise forms.ValidationError("Donor age must be between 18 and 65.")
        return age
    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        digits = "".join(ch for ch in phone if ch.isdigit())
        if len(digits) < 10 or len(digits) > 15:
            raise forms.ValidationError("Enter a valid phone number (10–15 digits).")
        return phone

class DonorSearchForm(forms.Form):
    blood_group = forms.ChoiceField(choices=[("", "Any blood group")] + Donor.BLOOD_GROUPS, required=False)
    state = forms.ChoiceField(
        choices=(),
        required=False,
        widget=location_widget("state", "Any state / union territory"),
    )
    district = forms.ChoiceField(
        choices=(),
        required=False,
        widget=location_widget("district", "Any district"),
    )
    city = forms.ChoiceField(
        choices=(),
        required=False,
        widget=location_widget("city", "Any city"),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        locations = get_india_locations()
        state = self.data.get("state", "") if self.is_bound else ""
        district = self.data.get("district", "") if self.is_bound else ""
        self.fields["state"].choices = [("", "Any state / union territory")] + [
            (name, name) for name in locations["states"]
        ]
        self.fields["district"].choices = [("", "Any district")] + [
            (name, name) for name in locations["districts"].get(state, [])
        ]
        self.fields["city"].choices = [("", "Any city")] + [
            (name, name) for name in locations["cities"].get(state, {}).get(district, [])
        ]
