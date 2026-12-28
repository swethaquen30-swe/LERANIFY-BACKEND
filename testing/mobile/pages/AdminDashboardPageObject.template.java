package com.example.learnify.qa.pages;

import static androidx.test.espresso.Espresso.onView;
import static androidx.test.espresso.action.ViewActions.click;
import static androidx.test.espresso.assertion.ViewAssertions.matches;
import static androidx.test.espresso.matcher.ViewMatchers.isDisplayed;
import static androidx.test.espresso.matcher.ViewMatchers.withId;

import com.example.learnify.R;

/** Page Object mapped to verified AdminDashboardActivity view IDs. */
public final class AdminDashboardPageObject {
    public AdminDashboardPageObject assertDisplayed() {
        onView(withId(R.id.card_manage_users)).check(matches(isDisplayed()));
        onView(withId(R.id.card_fee_management)).check(matches(isDisplayed()));
        onView(withId(R.id.card_events_holidays)).check(matches(isDisplayed()));
        onView(withId(R.id.card_announcements)).check(matches(isDisplayed()));
        return this;
    }

    public void openManageUsers() { onView(withId(R.id.card_manage_users)).perform(click()); }
    public void openFees() { onView(withId(R.id.card_fee_management)).perform(click()); }
    public void openEvents() { onView(withId(R.id.card_events_holidays)).perform(click()); }
    public void openAnnouncements() { onView(withId(R.id.card_announcements)).perform(click()); }
    public void tapProfileBadge() { onView(withId(R.id.txtProfileBadge)).perform(click()); }
}
