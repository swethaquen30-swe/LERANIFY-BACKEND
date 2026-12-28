package com.example.learnify.qa.pages;

import static androidx.test.espresso.Espresso.onView;
import static androidx.test.espresso.action.ViewActions.click;
import static androidx.test.espresso.assertion.ViewAssertions.matches;
import static androidx.test.espresso.matcher.ViewMatchers.isDisplayed;
import static androidx.test.espresso.matcher.ViewMatchers.withId;

import com.example.learnify.R;

/** Page Object mapped to verified AnnouncementsActivity view IDs. */
public final class AnnouncementsPageObject {
    public AnnouncementsPageObject assertDisplayed() {
        onView(withId(R.id.spinnerSendTo)).check(matches(isDisplayed()));
        onView(withId(R.id.cbSchedule)).check(matches(isDisplayed()));
        onView(withId(R.id.btnSend)).check(matches(isDisplayed()));
        return this;
    }

    public void toggleSchedule() { onView(withId(R.id.cbSchedule)).perform(click()); }
    public void tapSend() { onView(withId(R.id.btnSend)).perform(click()); }
}
