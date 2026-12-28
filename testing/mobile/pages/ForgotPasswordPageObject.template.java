package com.example.learnify.qa.pages;

import static androidx.test.espresso.Espresso.closeSoftKeyboard;
import static androidx.test.espresso.Espresso.onView;
import static androidx.test.espresso.action.ViewActions.click;
import static androidx.test.espresso.action.ViewActions.replaceText;
import static androidx.test.espresso.assertion.ViewAssertions.matches;
import static androidx.test.espresso.matcher.ViewMatchers.isDisplayed;
import static androidx.test.espresso.matcher.ViewMatchers.withId;

import com.example.learnify.R;

/** Page Object mapped to verified ForgotPasswordActivity view IDs. */
public final class ForgotPasswordPageObject {
    public ForgotPasswordPageObject assertDisplayed() {
        onView(withId(R.id.edtEmailUsername)).check(matches(isDisplayed()));
        onView(withId(R.id.edtNewPassword)).check(matches(isDisplayed()));
        onView(withId(R.id.edtConfirmNewPassword)).check(matches(isDisplayed()));
        onView(withId(R.id.btnResetPassword)).check(matches(isDisplayed()));
        return this;
    }

    public ForgotPasswordPageObject fillReset(String email, String pwd, String confirm) {
        onView(withId(R.id.edtEmailUsername)).perform(replaceText(email));
        onView(withId(R.id.edtNewPassword)).perform(replaceText(pwd));
        onView(withId(R.id.edtConfirmNewPassword)).perform(replaceText(confirm));
        closeSoftKeyboard();
        return this;
    }

    public void tapReset() { onView(withId(R.id.btnResetPassword)).perform(click()); }
    public void tapBackToLogin() { onView(withId(R.id.txtBackToLogin)).perform(click()); }
}
