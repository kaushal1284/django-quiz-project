from django.shortcuts import render, get_object_or_404, redirect
from .models import Quiz, Question, Answer, UserSubmission, UserAnswer, Event

def home(request):
    return render(request, "home.html")

def quiz_list(request):
    quizzes = Quiz.objects.all()
    return render(request, "quiz_list.html", {"quizzes": quizzes})

def start_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    questions = Question.objects.filter(quiz=quiz).prefetch_related("answer_set")
    return render(request, "quiz_attempt.html", {"quiz": quiz, "questions": questions})

def submit_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    user_name = request.POST.get("user_name")
    questions = Question.objects.filter(quiz=quiz)

    score = 0

    submission = UserSubmission.objects.create(
        quiz=quiz,
        user_name=user_name,
        score=0
    )

    for q in questions:
        selected = request.POST.get(str(q.id))
        if selected:
            ans = Answer.objects.get(id=selected)
            UserAnswer.objects.create(
                submission=submission,
                question=q,
                answer=ans,
                is_correct=ans.is_correct
            )
            if ans.is_correct:
                score += 1

    submission.score = score
    submission.save()

    return redirect("result", submission_id=submission.id)

def result(request, submission_id):
    submission = get_object_or_404(UserSubmission, id=submission_id)
    answers = UserAnswer.objects.filter(submission=submission)
    return render(request, "result.html", {"submission": submission, "answers": answers})

def events(request):
    events = Event.objects.all().order_by("date")
    return render(request, "events.html", {"events": events})
