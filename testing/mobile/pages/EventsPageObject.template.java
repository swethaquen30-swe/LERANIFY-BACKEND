package com.example.learnify.qa.pages;

import static androidx.test.espresso.Espresso.onView;
import static androidx.test.espresso.action.ViewActions.click;
import static androidx.test.espresso.assertion.ViewAssertions.matches;
import static androidx.test.espresso.matcher.ViewMatchers.isDisplayed;
import static androidx.test.espresso.matcher.ViewMatchers.withId;

import com.example.learnify.R;

/** Page Object mapped to verified EventsHolidaysActivity view IDs. */
public final class EventsPageObject {
    public EventsPageObject assertDisplayed() {
        onView(withId(R.id.recyclerEvents)).check(matches(isDisplayed()));
        onView(withId(R.id.fabAddEvent)).check(matches(isDisplayed()));
        return this;
    }

    public void openAddEvent() { onView(withId(R.id.fabAddEvent)).perform(click()); }
}
