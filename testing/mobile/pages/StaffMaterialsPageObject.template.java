package com.example.learnify.qa.pages;

import static androidx.test.espresso.Espresso.onView;
import static androidx.test.espresso.action.ViewActions.click;
import static androidx.test.espresso.assertion.ViewAssertions.matches;
import static androidx.test.espresso.matcher.ViewMatchers.isDisplayed;
import static androidx.test.espresso.matcher.ViewMatchers.withId;

import com.example.learnify.R;

/** Page Object mapped to verified UploadMaterialActivity view IDs. */
public final class StaffMaterialsPageObject {
    public StaffMaterialsPageObject assertDisplayed() {
        onView(withId(R.id.et_title)).check(matches(isDisplayed()));
        onView(withId(R.id.et_subject)).check(matches(isDisplayed()));
        onView(withId(R.id.et_class)).check(matches(isDisplayed()));
        onView(withId(R.id.button_select_file)).check(matches(isDisplayed()));
        onView(withId(R.id.button_upload)).check(matches(isDisplayed()));
        return this;
    }

    public void tapSelectFile() { onView(withId(R.id.button_select_file)).perform(click()); }
    public void tapUpload() { onView(withId(R.id.button_upload)).perform(click()); }
}
