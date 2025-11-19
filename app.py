from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector

app = Flask(__name__)
app.secret_key = 'super_secret_key'

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'movie_rec_system'
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

@app.route('/')
def home():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Movies ORDER BY ReleaseYear DESC")
    movies = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('home.html', movies=movies)

@app.route('/movie/<int:movie_id>', methods=['GET', 'POST'])
def movie_details(movie_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Handle Rating Submission
    if request.method == 'POST':
        if 'user_id' not in session:
            flash('Please login to rate.', 'danger')
            return redirect(url_for('login'))
        
        rating = request.form.get('rating')
        review = request.form.get('review')
        user_id = session['user_id']
        
        try:
            cursor.execute("INSERT INTO Ratings (UserID, MovieID, RatingValue, Review) VALUES (%s, %s, %s, %s)", 
                           (user_id, movie_id, rating, review))
            conn.commit()
            flash('Review submitted!', 'success')
            return redirect(url_for('movie_details', movie_id=movie_id))
        except:
            flash('You have already reviewed this movie.', 'warning')

    # Fetch Movie Details
    cursor.execute("SELECT * FROM Movies WHERE MovieID = %s", (movie_id,))
    movie = cursor.fetchone()

    # Fetch Reviews
    cursor.execute("""
        SELECT r.RatingValue AS rating, r.Review AS review_text, r.ReviewDate AS date, u.Name AS user_name
        FROM Ratings r JOIN Users u ON r.UserID = u.UserID 
        WHERE r.MovieID = %s ORDER BY r.ReviewDate DESC
    """, (movie_id,))
    reviews = cursor.fetchall()

    # Fetch Recommendations
    cursor.execute("""
        SELECT DISTINCT m.* FROM Movies m
        JOIN MovieGenres mg ON m.MovieID = mg.MovieID
        WHERE mg.GenreID IN (SELECT GenreID FROM MovieGenres WHERE MovieID = %s)
        AND m.MovieID != %s ORDER BY RAND() LIMIT 4
    """, (movie_id, movie_id))
    recommendations = cursor.fetchall()

    cursor.close()
    conn.close()
    return render_template('movie_details.html', movie=movie, reviews=reviews, recommendations=recommendations)

@app.route('/watchlist')
def watchlist():
    if 'user_id' not in session:
        flash('Please login to view your watchlist.', 'danger')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT w.WatchlistID, m.* FROM Watchlists w
        JOIN Movies m ON w.MovieID = m.MovieID
        WHERE w.UserID = %s
        ORDER BY w.DateAdded DESC
    """, (session['user_id'],))
    saved_movies = cursor.fetchall()
    
    cursor.close()
    conn.close()
    return render_template('watchlist.html', movies=saved_movies)

# --- FIXED WATCHLIST FUNCTION ---
@app.route('/add_to_watchlist/<int:movie_id>')
def add_to_watchlist(movie_id):
    if 'user_id' not in session:
        flash('Please login first.', 'danger')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Check if movie already exists for this user
    cursor.execute("SELECT * FROM Watchlists WHERE UserID = %s AND MovieID = %s", 
                   (session['user_id'], movie_id))
    existing_item = cursor.fetchone()

    if existing_item:
        flash('This movie is already in your Watchlist!', 'warning')
    else:
        # 2. If not found, insert it
        cursor.execute("INSERT INTO Watchlists (UserID, MovieID) VALUES (%s, %s)", 
                       (session['user_id'], movie_id))
        conn.commit()
        flash('Added to Watchlist!', 'success')

    cursor.close()
    conn.close()
    return redirect(url_for('movie_details', movie_id=movie_id))

@app.route('/remove_watchlist/<int:watchlist_id>')
def remove_watchlist(watchlist_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM Watchlists WHERE WatchlistID = %s", (watchlist_id,))
    conn.commit()
    cursor.close()
    conn.close()
    flash('Movie removed from watchlist.', 'info')
    return redirect(url_for('watchlist'))

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Admins WHERE Email = %s AND Password = %s", (email, password))
        admin = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if admin:
            session['is_admin'] = True
            session['admin_name'] = admin['Name']
            return redirect(url_for('add_movie'))
        else:
            flash('Invalid Admin Credentials', 'danger')
    return render_template('admin_login.html')

@app.route('/admin/add_movie', methods=['GET', 'POST'])
def add_movie():
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        title = request.form['title']
        desc = request.form['description']
        year = request.form['year']
        poster = request.form['poster']
        genre_id = request.form['genre_id']

        cursor.execute("INSERT INTO Movies (Title, Description, ReleaseYear, poster_url) VALUES (%s, %s, %s, %s)",
                       (title, desc, year, poster))
        movie_id = cursor.lastrowid
        cursor.execute("INSERT INTO MovieGenres (MovieID, GenreID) VALUES (%s, %s)", (movie_id, genre_id))
        conn.commit()
        flash(f'Movie "{title}" added successfully!', 'success')

    cursor.execute("SELECT * FROM Genres")
    genres = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('add_movie.html', genres=genres)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO Users (Name, Email, Password) VALUES (%s, %s, %s)", 
                           (request.form['name'], request.form['email'], request.form['password']))
            conn.commit()
            flash('Registered! Please login.', 'success')
            return redirect(url_for('login'))
        except:
            flash('Email already exists.', 'danger')
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Users WHERE Email = %s AND Password = %s", 
                       (request.form['email'], request.form['password']))
        user = cursor.fetchone()
        if user:
            session['user_id'] = user['UserID']
            session['user_name'] = user['Name']
            return redirect(url_for('home'))
        else:
            flash('Invalid login.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)