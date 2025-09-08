import sqlite3, hashlib, os

def db_init():
	conn = sqlite3.connect('estore.db')

	cursor = conn.cursor()
	cursor.execute('''
		CREATE TABLE IF NOT EXISTS users (
			id INTEGER PRIMARY KEY,
			name TEXT NOT NULL,
			email VARCHAR(255) NOT NULL UNIQUE,
			password VARCHAR(255) NOT NULL,
			is_admin TINYINT DEFAULT(0)
		);
	''')

	cursor.execute('''
		CREATE TABLE IF NOT EXISTS phones (
			id	INTEGER PRIMARY KEY,
			name TEXT NOT NULL,
			price INTEGER NOT NULL,
			quantity INTEGER DEFAULT(0),
			image TEXT NOT NULL,
			brand TEXT NOT NULL,
			description TEXT
		);
	''')

	cursor.execute('''
		CREATE TABLE IF NOT EXISTS purchases(
			id INTEGER PRIMARY KEY,
			users_id INTEGER NOT NULL,
			phones_id INTEGER NOT NULL,
			purchase_date DATETIME,
			price INTEGER NOT NULL,
			
			FOREIGN KEY(users_id) REFERENCES users(id),
			FOREIGN KEY(phones_id) REFERENCES phones(id)
		);
	''')

	cursor.execute('''
		CREATE TABLE IF NOT EXISTS state (
			id INTEGER PRIMARY KEY,
			already_filled TINYINT DEFAULT(0)
		)
	''')


	cursor.execute("SELECT already_filled FROM state WHERE id=1")
	res = cursor.fetchone()
	
	if (res is None):
		cursor.execute("INSERT INTO state (id, already_filled) VALUES(1, 0)")
		conn.commit()

	if(res is None or res[0] == 0):
		password = hashlib.sha256(b'admin').hexdigest()

		cursor.execute(f'''
			INSERT INTO users (id, name, email, password, is_admin) VALUES (1, 'Admin', 'admin', '{password}', 1) 
		''') #insecure as hell, but who gives a damn...
		conn.commit()

		cursor.execute("UPDATE state SET already_filled = ? WHERE id = ?", (1, 1))
		conn.commit()