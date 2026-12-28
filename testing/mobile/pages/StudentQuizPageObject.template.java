package com.example.learnify.qa.pages;

import static androidx.test.espresso.Espresso.onView;
import static androidx.test.espresso.action.ViewActions.click;
import static androidx.test.espresso.assertion.ViewAssertions.matches;
import static androidx.test.espresso.matcher.ViewMatchers.isDisplayed;
import static androidx.test.espresso.matcher.ViewMatchers.withId;

import com.example.learnify.R;

/** Page Object mapped to verified AiQuizActivity / QuizPlayerActivity view IDs. */
public final class StudentQuizPageObject {
    public StudentQuizPageObject assertSetupDisplayed() {
        onView(withId(R.id.spinnerSubjectAi)).check(matches(isDisplayed()));
        onView(withId(R.id.spinnerLevel)).check(matches(isDisplayed()));
        onView(withId(R.id.btnStartQuiz)).check(matches(isDisplayed()));
        return this;
    }

    public StudentQuizPageObject assertQuestionDisplayed() {
        onView(withId(R.id.question_text)).check(matches(isDisplayed()));
        onView(withId(R.id.options_radio_group)).check(matches(isDisplayed()));
        onView(withId(R.id.btnNextQuestion)).check(matches(isDisplayed()));
        return this;
    }

    public void selectOptionA() { onView(withId(R.id.option1)).perform(click()); }
    public void tapNextOrSubmit() { onView(withId(R.id.btnNextQuestion)).perform(click()); }
    public void tapStartQuiz() { onView(withId(R.id.btnStartQuiz)).perform(click()); }
}
