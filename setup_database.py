import mysql.connector

# --- CONFIGURATION ---
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # Leave empty for XAMPP
    'database': 'movie_rec_system'
}

def populate_data():
    try:
        # 1. Connect to the database
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        print("✅ Connected to database successfully!")

        # 2. Insert Genres
        genres = ['Action', 'Sci-Fi', 'Drama', 'Comedy', 'Horror', 'Romance']
        print("... Inserting Genres")
        for g in genres:
            try:
                cursor.execute("INSERT INTO Genres (GenreName) VALUES (%s)", (g,))
            except mysql.connector.Error as err:
                pass # Genre likely exists, skip error

        # 3. Insert Movies (Expanded List of 15)
        movies = [
            ("Inception", "A thief who steals corporate secrets through the use of dream-sharing technology.", 2010, "https://image.tmdb.org/t/p/w500/9gk7admal4zl1h5c42825687.jpg"),
            ("Interstellar", "A team of explorers travel through a wormhole in space.", 2014, "https://image.tmdb.org/t/p/w500/gEU2QniL6E77NI6lCU6MxlNBvIx.jpg"),
            ("The Dark Knight", "Batman raises the stakes in his war on crime.", 2008, "https://image.tmdb.org/t/p/w500/qJ2tW6WMUDux911r6m7haRef0WH.jpg"),
            ("Avengers: Endgame", "After the devastating events of Infinity War, the universe is in ruins.", 2019, "https://image.tmdb.org/t/p/w500/or06FN3Dka5tukK1e9sl16pB3iy.jpg"),
            ("Parasite", "Greed and class discrimination threaten the relationship between the Park family and the Kim clan.", 2019, "https://image.tmdb.org/t/p/w500/7IiTTgloJzvGI1TAYymCfbfl3vT.jpg"),
            ("The Hangover", "Three buddies wake up from a bachelor party in Las Vegas, with no memory of the previous night.", 2009, "https://image.tmdb.org/t/p/w500/ulNghV0zb40XgGZ00C16l6n945y.jpg"),
            ("Superbad", "Two co-dependent high school seniors are forced to deal with separation as they go off to college.", 2007, "https://image.tmdb.org/t/p/w500/ek8e8txUyUwd2BNqj6lFEerJfbq.jpg"),
            ("The Conjuring", "Paranormal investigators work to help a family terrorized by a dark presence in their farmhouse.", 2013, "https://image.tmdb.org/t/p/w500/wVYREutTvI2tmxr6rz00CIV0rPR.jpg"),
            ("It", "In the summer of 1989, a group of bullied kids band together to destroy a shape-shifting monster.", 2017, "https://image.tmdb.org/t/p/w500/9E2y5Q7WlCVNEhP5GiVTJhEhx1o.jpg"),
            ("Titanic", "A seventeen-year-old aristocrat falls in love with a kind but poor artist aboard the ill-fated R.M.S. Titanic.", 1997, "https://image.tmdb.org/t/p/w500/9xjZS2rlVxm8SFx8kPC3aIGCOYQ.jpg"),
            ("The Notebook", "A poor yet passionate young man falls in love with a rich young woman, giving her a sense of freedom.", 2004, "https://image.tmdb.org/t/p/w500/rNzQy5GMpenMJkc54yYahYY1OST.jpg"),
            ("Gladiator", "A former Roman General sets out to exact vengeance against the corrupt emperor who murdered his family.", 2000, "https://image.tmdb.org/t/p/w500/ty8TGRuvJLPUmAR1H1nRIsgwvim.jpg"),
            ("Joker", "During the 1980s, a failed stand-up comedian is driven insane and turns to a life of crime and chaos.", 2019, "https://image.tmdb.org/t/p/w500/udDclJoHjfjb8Ekgsd4FDteOkCU.jpg"),
            ("La La Land", "While navigating their careers in Los Angeles, a pianist and an actress fall in love while attempting to reconcile their aspirations for the future.", 2016, "https://image.tmdb.org/t/p/w500/uDO8zWDhfWzEXp54PkkkBenxSOA.jpg"),
            ("Get Out", "A young African-American visits his white girlfriend's parents for the weekend, where his simmering uneasiness about their reception of him reaches a boiling point.", 2017, "https://image.tmdb.org/t/p/w500/tFXcEccSQMf3lfhfXKSU9iRBpa3.jpg")
        ]
        
        print("... Inserting Movies")
        for m in movies:
            # Check if movie exists first to avoid duplicates
            cursor.execute("SELECT MovieID FROM Movies WHERE Title = %s", (m[0],))
            if not cursor.fetchone():
                cursor.execute("INSERT INTO Movies (Title, Description, ReleaseYear, poster_url) VALUES (%s, %s, %s, %s)", m)
                print(f"   + Added: {m[0]}")
            else:
                print(f"   - Skipped: {m[0]} (Already exists)")

        # 4. Link Movies to Genres (Expanded Mapping)
        movie_genres = {
            "Inception": ["Action", "Sci-Fi"],
            "Interstellar": ["Sci-Fi", "Drama"],
            "The Dark Knight": ["Action", "Drama"],
            "Avengers: Endgame": ["Action", "Sci-Fi"],
            "Parasite": ["Drama", "Comedy"],
            "The Hangover": ["Comedy"],
            "Superbad": ["Comedy"],
            "The Conjuring": ["Horror"],
            "It": ["Horror"],
            "Titanic": ["Romance", "Drama"],
            "The Notebook": ["Romance", "Drama"],
            "Gladiator": ["Action", "Drama"],
            "Joker": ["Drama"],
            "La La Land": ["Romance", "Drama"],
            "Get Out": ["Horror", "Drama"]
        }

        print("... Linking Movies to Genres")
        for movie_title, genre_list in movie_genres.items():
            # Get Movie ID
            cursor.execute("SELECT MovieID FROM Movies WHERE Title = %s", (movie_title,))
            m_id_row = cursor.fetchone()
            
            if m_id_row:
                m_id = m_id_row[0]
                for g_name in genre_list:
                    # Get Genre ID
                    cursor.execute("SELECT GenreID FROM Genres WHERE GenreName = %s", (g_name,))
                    g_id_row = cursor.fetchone()
                    
                    if g_id_row:
                        g_id = g_id_row[0]
                        # Insert into Bridge Table (Ignore if already exists)
                        try:
                            cursor.execute("INSERT INTO MovieGenres (MovieID, GenreID) VALUES (%s, %s)", (m_id, g_id))
                        except:
                            pass 

        conn.commit()
        print("✅ Data population complete!")

    except mysql.connector.Error as err:
        print(f"❌ Error: {err}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    populate_data()