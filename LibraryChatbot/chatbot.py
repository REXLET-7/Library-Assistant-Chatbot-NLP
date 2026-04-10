import spacy
import sqlite3
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB

nlp = spacy.load("en_core_web_sm")

training_sentences = [
    # Greetings
    "hi", "hello", "hey", "good morning", "good evening",
    
    # Goodbye
    "bye", "goodbye", "see you", "exit",
    
    # Thanks
    "thanks", "thank you", "thanks a lot",
    
    # Book search
    "find python book", "do you have java book",
    "is data science available", "search book",
    "find book", "check availability",
    
    # Timing
    "library timing", "when open library", "what are timings",
    
    # Recommendation
    "recommend book", "suggest something", "any good books",
    
    # Author
    "who wrote python", "author of java", "who is author",
    
    # Help
    "help", "what can you do", "options"
]

labels = [
    # Greetings
    "greeting", "greeting", "greeting", "greeting", "greeting",
    
    # Goodbye
    "goodbye", "goodbye", "goodbye", "goodbye",
    
    # Thanks
    "thanks", "thanks", "thanks",
    
    # Book search
    "search_book", "search_book",
    "search_book", "search_book",
    "search_book", "search_book",
    
    # Timing
    "timing", "timing", "timing",
    
    # Recommendation
    "recommend", "recommend", "recommend",
    
    # Author
    "author", "author", "author",
    
    # Help
    "help", "help", "help"
]

vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(training_sentences)

model = MultinomialNB()
model.fit(X, labels)

def get_book(title):
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM books WHERE title LIKE ?", ('%' + title + '%',))
    result = cursor.fetchone()
    conn.close()
    return result

def get_response(user_input):
    user_input = user_input.lower()

    # Convert input to vector
    user_vec = vectorizer.transform([user_input])
    intent = model.predict(user_vec)[0]

    # NLP keyword extraction
    doc = nlp(user_input)
    keywords = [token.lemma_ for token in doc if token.pos_ in ["NOUN", "PROPN"]]

    # 🔹 Greeting
    if intent == "greeting":
        return "Hello 👋! Welcome to Smart Library Chatbot. How can I help you?"

    # 🔹 Goodbye
    elif intent == "goodbye":
        return "Goodbye 👋! Visit again."

    # 🔹 Thanks
    elif intent == "thanks":
        return "You're welcome 😊!"

    # 🔹 Help
    elif intent == "help":
        return "I can help you find books, check availability, recommend books, and tell authors 📚"

    # 🔹 Search Book
    elif intent == "search_book":
        for word in keywords:
            book = get_book(word)
            if book:
                status = "Available ✅" if book[3] == 1 else "Not Available ❌"
                return f"{book[1].title()} by {book[2]} → {status}"
        return "Book not found ❌"

    # 🔹 Library Timing
    elif intent == "timing":
        return "Library is open from 9 AM to 6 PM ⏰"

    # 🔹 Recommend Books
    elif intent == "recommend":
        return "I recommend Python, Machine Learning, or Data Science books 📚"

    # 🔹 Author Info
    elif intent == "author":
        for word in keywords:
            book = get_book(word)
            if book:
                return f"The author of {book[1].title()} is {book[2]} ✍️"
        return "Book not found ❌"

    # 🔹 Default Response
    return "Sorry 😅, I didn't understand. Try asking about books or type 'help'."
def get_book(keyword):
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM books WHERE title LIKE ?", ('%' + keyword + '%',))
    book = cursor.fetchone()

    conn.close()
    return book