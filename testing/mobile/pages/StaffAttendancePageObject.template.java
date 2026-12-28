package com.example.learnify.qa.pages;

import static androidx.test.espresso.Espresso.onView;
import static androidx.test.espresso.action.ViewActions.click;
import static androidx.test.espresso.assertion.ViewAssertions.matches;
import static androidx.test.espresso.matcher.ViewMatchers.isDisplayed;
import static androidx.test.espresso.matcher.ViewMatchers.withId;

import com.example.learnify.R;

/** Page Object mapped to verified StaffAttendanceActivity view IDs. */
public final class StaffAttendancePageObject {
    public StaffAttendancePageObject assertDisplayed() {
        onView(withId(R.id.recycler_view_students)).check(matches(isDisplayed()));
        onView(withId(R.id.button_submit_attendance)).check(matches(isDisplayed()));
        onView(withId(R.id.text_present_count)).check(matches(isDisplayed()));
        onView(withId(R.id.text_absent_count)).check(matches(isDisplayed()));
        return this;
    }

    public void tapSubmit() { onView(withId(R.id.button_submit_attendance)).perform(click()); }
    public void tapBack() { onView(withId(R.id.image_back_arrow)).perform(click()); }
}
