package com.example.learnify.qa.pages;

import static androidx.test.espresso.Espresso.onView;
import static androidx.test.espresso.assertion.ViewAssertions.matches;
import static androidx.test.espresso.matcher.ViewMatchers.isDisplayed;
import static androidx.test.espresso.matcher.ViewMatchers.withId;

import com.example.learnify.R;

/** Page Object mapped to verified StaffProfileActivity view IDs. */
public final class StaffProfilePageObject {
    public StaffProfilePageObject assertDisplayed() {
        onView(withId(R.id.staff_name)).check(matches(isDisplayed()));
        onView(withId(R.id.tv_email_value)).check(matches(isDisplayed()));
        onView(withId(R.id.tv_phone_value)).check(matches(isDisplayed()));
        return this;
    }
}
