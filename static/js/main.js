document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.querySelector(".menu-toggle");
  const nav = document.querySelector(".nav-links");
  if (toggle && nav) {
    toggle.addEventListener("click", () => {
      const open = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", String(open));
    });
  }

  const themeToggle = document.querySelector(".theme-toggle");
  const setThemeButton = () => {
    const isDark = document.documentElement.dataset.theme === "dark";
    if (themeToggle) {
      themeToggle.textContent = isDark ? "Light mode" : "Dark mode";
      themeToggle.setAttribute("aria-pressed", String(isDark));
      themeToggle.setAttribute("aria-label", `Switch to ${isDark ? "light" : "dark"} mode`);
    }
  };
  setThemeButton();
  if (themeToggle) {
    themeToggle.addEventListener("click", () => {
      const nextTheme = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      document.documentElement.dataset.theme = nextTheme;
      localStorage.setItem("blood-donor-theme", nextTheme);
      setThemeButton();
    });
  }

  const passwordToggle = document.querySelector("[data-password-toggle]");
  if (passwordToggle) {
    const passwordInput = document.getElementById(passwordToggle.getAttribute("aria-controls"));
    if (passwordInput) {
      passwordToggle.addEventListener("click", () => {
        const showPassword = passwordInput.type === "password";
        passwordInput.type = showPassword ? "text" : "password";
        passwordToggle.textContent = showPassword ? "Hide password" : "Show password";
        passwordToggle.setAttribute("aria-pressed", String(showPassword));
      });
    }
  }

  const locationForms = Array.from(document.querySelectorAll("[data-location-picker]"));
  if (locationForms.length) {
    fetch(locationForms[0].dataset.locationsUrl)
      .then((response) => {
        if (!response.ok) {
          throw new Error(`Location data request failed with status ${response.status}`);
        }
        return response.json();
      })
      .then((locations) => {
        locationForms.forEach((form) => setupLocationPicker(form, locations));
      })
      .catch((error) => {
        locationForms.forEach((form) => {
          const message = form.querySelector(".location-data-error");
          if (message) {
            message.hidden = false;
          }
        });
        console.error("Could not load India location options.", error);
      });
  }
});

function setupLocationPicker(form, locations) {
  const state = form.querySelector('[data-location-level="state"]');
  const district = form.querySelector('[data-location-level="district"]');
  const city = form.querySelector('[data-location-level="city"]');
  if (!state || !district || !city) {
    return;
  }
  const otherCity = form.querySelector("#id_other_city");
  const otherCityField = otherCity ? otherCity.closest(".field") : null;

  function populate(select, values, preserveValue) {
    const selected = preserveValue ? select.value : "";
    select.replaceChildren(new Option(select.dataset.placeholder || "Select", ""));
    values.forEach((value) => select.add(new Option(value, value)));
    if (otherCity && select === city) {
      select.add(new Option("My city is not listed", "__other__"));
    }
    if (values.includes(selected) || (otherCity && select === city && selected === "__other__")) {
      select.value = selected;
    }
  }

  function updateOtherCity() {
    if (otherCity && otherCityField) {
      const show = city.value === "__other__";
      otherCityField.hidden = !show;
      otherCity.required = show;
    }
  }

  function updateCities(preserveValue) {
    const citiesForState = locations.cities[state.value] || {};
    const availableCities = citiesForState[district.value] || [];
    populate(city, availableCities, preserveValue);
    updateOtherCity();
  }

  function updateDistricts(preserveValue) {
    const availableDistricts = locations.districts[state.value] || [];
    populate(district, availableDistricts, preserveValue);
    updateCities(preserveValue);
  }

  state.addEventListener("change", () => updateDistricts(false));
  district.addEventListener("change", () => updateCities(false));
  city.addEventListener("change", updateOtherCity);
  updateDistricts(true);
}
