from flask import Flask, render_template, request, redirect, session
import requests
import random
import html

app = Flask(__name__)
app.secret_key = 'secret123'


# 🎯 Fetch questions from API based on level
def get_questions(level, used_questions):
    difficulty_map = {
        1: "easy",
        2: "medium",
        3: "hard"
    }

    difficulty = difficulty_map.get(level, "easy")

    url = f"https://opentdb.com/api.php?amount=15&difficulty={difficulty}&type=multiple"

    response = requests.get(url)
    data = response.json()

    questions = []

    for item in data["results"]:
        question_text = html.unescape(item["question"])

        # ❌ skip if already used
        if question_text in used_questions:
            continue

        options = item["incorrect_answers"]
        options.append(item["correct_answer"])
        random.shuffle(options)

        questions.append({
            "question": question_text,
            "options": [html.unescape(opt) for opt in options],
            "answer": html.unescape(item["correct_answer"])
        })

    return questions[:10]   # only 10 questions

# 🏠 Home Page
@app.route('/')
def home():
    return render_template('index.html')


# 🎮 Start Game
@app.route('/start')
def start():
    level = session.get('level', 1)

    # get previously used questions
    used_questions = session.get('used_questions', [])

    new_questions = get_questions(level, used_questions)

    # store updated used questions
    for q in new_questions:
        used_questions.append(q["question"])

    session['used_questions'] = used_questions
    session['questions'] = new_questions
    session['score'] = 0
    session['q_index'] = 0

    return redirect('/quiz')
# ❓ Quiz Page
@app.route('/quiz')
def quiz():
    if 'questions' not in session:
        return redirect('/start')

    q_index = session.get('q_index', 0)
    questions = session.get('questions', [])

    if q_index >= len(questions):
        return redirect('/result')

    current_question = questions[q_index]

    # ✅ ADD THIS LINE
    progress = int((q_index + 1) / len(questions) * 100)

    return render_template(
        'quiz.html',
        q=current_question,
        qno=q_index + 1,
        level=session.get('level', 1),
        progress=progress   # ✅ PASS IT HERE
    )

# ✅ Answer Handling
@app.route('/answer', methods=['POST'])
def answer():
    selected = request.form.get('answer')

    q_index = session.get('q_index', 0)
    score = session.get('score', 0)
    questions = session.get('questions', [])

    if q_index < len(questions):
        correct_answer = questions[q_index]["answer"]

        if selected == correct_answer:
            score += 1

    session['score'] = score
    session['q_index'] = q_index + 1

    return redirect('/quiz')


# 🏁 Result Page
@app.route('/result')
def result():
    level = session.get('level', 1)
    score = session.get('score', 0)
    questions = session.get('questions', [])
    total = len(questions)

    if score == total:
        message = "Level Passed 🎉"
        session['level'] = level + 1   # unlock next level
    else:
        message = "Level Failed ❌"
        session['used_questions'] = []

    # reset for next round
    session['score'] = 0
    session['q_index'] = 0

    return render_template(
        'result.html',
        message=message,
        level=level,
        score=score,
        total=total
    )


# ▶️ Run App
if __name__ == '__main__':
    app.run(debug=True)