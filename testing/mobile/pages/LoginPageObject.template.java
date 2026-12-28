package com.example.learnify.qa.pages;

import static androidx.test.espresso.Espresso.closeSoftKeyboard;
import static androidx.test.espresso.Espresso.onData;
import static androidx.test.espresso.Espresso.onView;
import static androidx.test.espresso.action.ViewActions.clearText;
import static androidx.test.espresso.action.ViewActions.click;
import static androidx.test.espresso.action.ViewActions.replaceText;
import static androidx.test.espresso.assertion.ViewAssertions.matches;
import static androidx.test.espresso.matcher.ViewMatchers.isDisplayed;
import static androidx.test.espresso.matcher.ViewMatchers.withId;
import static org.hamcrest.Matchers.hasToString;

import com.example.learnify.R;

/** Page Object mapped to verified Learnify2 LoginActivity view IDs. */
public final class LoginPageObject {
    public LoginPageObject assertDisplayed() {
        onView(withId(R.id.spinnerRole)).check(matches(isDisplayed()));
        onView(withId(R.id.edtEmail)).check(matches(isDisplayed()));
        onView(withId(R.id.edtPassword)).check(matches(isDisplayed()));
        onView(withId(R.id.btnLogin)).check(matches(isDisplayed()));
        return this;
    }

    public LoginPageObject selectRole(String role) {
        onView(withId(R.id.spinnerRole)).perform(click());
        onData(hasToString(role)).perform(click());
        return this;
    }

    public LoginPageObject enterCredentials(String email, String password) {
        onView(withId(R.id.edtEmail)).perform(clearText(), replaceText(email));
        onView(withId(R.id.edtPassword)).perform(clearText(), replaceText(password));
        closeSoftKeyboard();
        return this;
    }

    public void tapLogin() {
        onView(withId(R.id.btnLogin)).perform(click());
    }

    public void tapForgotPassword() {
        onView(withId(R.id.txtForgotPassword)).perform(click());
    }

    public void tapPremium() {
        onView(withId(R.id.btnPremium)).perform(click());
    }
}
