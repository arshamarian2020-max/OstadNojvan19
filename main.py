
from flask import Flask, render_template, request
from lessons import books
import os
import json

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def get_statistics():
    stats = {}
    total_books = 0
    total_chapters = 0

    for grade, fields in books.items():
        book_count = sum(len(field_books) for field_books in fields.values())
        chapter_count = sum(
            len(chapters)
            for field_books in fields.values()
            for chapters in field_books.values()
        )

        stats[grade] = {
            "books": book_count,
            "chapters": chapter_count
        }

        total_books += book_count
        total_chapters += chapter_count

    return stats, total_books, total_chapters


@app.route("/")
def home():
    stats, total_books, total_chapters = get_statistics()

    return render_template(
        "index.html",
        grade_stats=stats,
        total_books=total_books,
        total_chapters=total_chapters
    )


@app.route("/progress")
def progress():
    return render_template("progress.html")


@app.route("/grade/<grade>")
def grade_page(grade):
    if grade not in books:
        return "پایه مورد نظر پیدا نشد", 404

    return render_template(
        "grade.html",
        grade=grade,
        books=books[grade]
    )


@app.route("/chapter/<grade>/<path:field>/<path:book>/<int:chapter_number>")
def chapter_page(grade, field, book, chapter_number):

    if grade not in books:
        return "پایه پیدا نشد", 404

    if field not in books[grade]:
        return "رشته پیدا نشد", 404

    if book not in books[grade][field]:
        return "کتاب پیدا نشد", 404

    chapters = books[grade][field][book]

    if chapter_number < 1 or chapter_number > len(chapters):
        return "فصل پیدا نشد", 404

    chapter = chapters[chapter_number - 1]

    file_path = os.path.join(
        BASE_DIR,
        "content",
        grade,
        field,
        book,
        f"chapter{chapter_number}.json"
    )

    if not os.path.exists(file_path):
        return "محتوای فصل پیدا نشد", 404

    with open(file_path, "r", encoding="utf-8") as file:
        lesson = json.load(file)

    return render_template(
        "chapter.html",
        grade=grade,
        field=field,
        book=book,
        chapter=chapter,
        chapter_number=chapter_number,
        lesson=lesson
    )


@app.route("/search")
def search():
    query = request.args.get("q", "").strip()

    results = []

    if query:
        for grade, fields in books.items():
            for field, field_books in fields.items():
                for book_name, chapters in field_books.items():

                    if query in book_name:
                        results.append({
                            "grade": grade,
                            "field": field,
                            "book": book_name,
                            "chapter": None,
                            "number": None
                        })

                    for number, chapter in enumerate(chapters, 1):
                        if query in chapter:
                            results.append({
                                "grade": grade,
                                "field": field,
                                "book": book_name,
                                "chapter": chapter,
                                "number": number
                            })

    return render_template(
        "search.html",
        query=query,
        results=results
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)

