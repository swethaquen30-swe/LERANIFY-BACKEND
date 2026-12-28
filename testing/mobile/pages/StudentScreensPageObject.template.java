package com.example.learnify.qa.pages;

import static androidx.test.espresso.Espresso.onView;
import static androidx.test.espresso.assertion.ViewAssertions.matches;
import static androidx.test.espresso.matcher.ViewMatchers.isDisplayed;
import static androidx.test.espresso.matcher.ViewMatchers.withId;

import com.example.learnify.R;

/** Page Object mapped to verified MyClassesActivity, StudyMaterialsActivity & StudentProfileActivity view IDs. */
public final class StudentScreensPageObject {
    public void assertMyClassesDisplayed() {
        onView(withId(R.id.txtGradeAndSection)).check(matches(isDisplayed()));
        onView(withId(R.id.recyclerSubjects)).check(matches(isDisplayed()));
    }

    public void assertStudyMaterialsDisplayed() {
        onView(withId(R.id.chipGroup)).check(matches(isDisplayed()));
        onView(withId(R.id.recyclerStudyMaterials)).check(matches(isDisplayed()));
    }

    public void assertStudentProfileDisplayed() {
        onView(withId(R.id.fullName)).check(matches(isDisplayed()));
        onView(withId(R.id.email)).check(matches(isDisplayed()));
        onView(withId(R.id.passwordValue)).check(matches(isDisplayed()));
    }
}
