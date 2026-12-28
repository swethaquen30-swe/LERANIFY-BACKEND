package com.example.learnify.qa.pages;

import static androidx.test.espresso.Espresso.onView;
import static androidx.test.espresso.action.ViewActions.click;
import static androidx.test.espresso.assertion.ViewAssertions.matches;
import static androidx.test.espresso.matcher.ViewMatchers.isDisplayed;
import static androidx.test.espresso.matcher.ViewMatchers.withId;

import com.example.learnify.R;

/** Page Object mapped to verified ManageUsersActivity view IDs. */
public final class ManageUsersPageObject {
    public ManageUsersPageObject assertDisplayed() {
        onView(withId(R.id.recyclerViewUsers)).check(matches(isDisplayed()));
        onView(withId(R.id.fabAddUser)).check(matches(isDisplayed()));
        return this;
    }

    public void openAddUserForm() { onView(withId(R.id.fabAddUser)).perform(click()); }
    public void cancelForm() { onView(withId(R.id.btnCancel)).perform(click()); }
    public void saveForm() { onView(withId(R.id.btnSave)).perform(click()); }
}
