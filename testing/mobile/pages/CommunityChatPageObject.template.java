package com.example.learnify.qa.pages;

import static androidx.test.espresso.Espresso.closeSoftKeyboard;
import static androidx.test.espresso.Espresso.onView;
import static androidx.test.espresso.action.ViewActions.click;
import static androidx.test.espresso.action.ViewActions.replaceText;
import static androidx.test.espresso.assertion.ViewAssertions.matches;
import static androidx.test.espresso.matcher.ViewMatchers.isDisplayed;
import static androidx.test.espresso.matcher.ViewMatchers.withId;

import com.example.learnify.R;

/** Page Object mapped to verified CommunityChatActivity view IDs. */
public final class CommunityChatPageObject {
    public CommunityChatPageObject assertDisplayed() {
        onView(withId(R.id.recyclerChat)).check(matches(isDisplayed()));
        onView(withId(R.id.editMessage)).check(matches(isDisplayed()));
        onView(withId(R.id.btnSend)).check(matches(isDisplayed()));
        return this;
    }

    public CommunityChatPageObject typeMessage(String text) {
        onView(withId(R.id.editMessage)).perform(replaceText(text));
        closeSoftKeyboard();
        return this;
    }

    public void tapSend() { onView(withId(R.id.btnSend)).perform(click()); }
    public void tapBack() { onView(withId(R.id.btnBack)).perform(click()); }
}
