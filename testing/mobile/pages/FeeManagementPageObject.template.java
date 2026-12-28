package com.example.learnify.qa.pages;

import static androidx.test.espresso.Espresso.onView;
import static androidx.test.espresso.action.ViewActions.click;
import static androidx.test.espresso.assertion.ViewAssertions.matches;
import static androidx.test.espresso.matcher.ViewMatchers.isDisplayed;
import static androidx.test.espresso.matcher.ViewMatchers.withId;

import com.example.learnify.R;

/** Page Object mapped to verified FeeManagementActivity view IDs. */
public final class FeeManagementPageObject {
    public FeeManagementPageObject assertDisplayed() {
        onView(withId(R.id.rvFeesList)).check(matches(isDisplayed()));
        onView(withId(R.id.fabAddFee)).check(matches(isDisplayed()));
        return this;
    }

    public void filterAll() { onView(withId(R.id.chipAll)).perform(click()); }
    public void filterPaid() { onView(withId(R.id.chipPaid)).perform(click()); }
    public void filterPending() { onView(withId(R.id.chipPending)).perform(click()); }
    public void toggleAddForm() { onView(withId(R.id.fabAddFee)).perform(click()); }
}
