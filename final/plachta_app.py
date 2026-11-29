##### FINAL - Part 2 #####
##### CSEC-380/480 - David Plachta ####

'''
2) 10 Points: Flask/Jinja/Regex/Logging. See PDF for Instructions.
'''

from flask import Flask, render_template, request, redirect, url_for
import re
import logging
from jinja2 import Environment, FileSystemLoader
import psycopg2

# Instantiate Flask app and setup logging
app = Flask(__name__)

def custom_logger(log_name):
    logger = logging.getLogger(__name__)

    logger.setLevel(logging.DEBUG)
    
    log_format = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    ##handlers - pretty much same for both, just swap out logging level and names
    stream_handler = logging.StreamHandler()
    stream_handler.setLevel(logging.DEBUG)
    stream_handler.setFormatter(log_format)
    logger.addHandler(stream_handler)

    file_handler = logging.FileHandler(log_name)
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(log_format)
    logger.addHandler(file_handler)

    return logger

logger = custom_logger("web_log.log")

# Add Flask route that targets the root directory
@app.route('/')

def index():
    fields = {
        'first_name': {
            'name': 'firstname',
            'description': 'First Name:',
            'placeholder': 'Enter your first name'
        },
        'last_name': {
            'name': 'lastname',
            'description': 'Last Name:',
            'placeholder': 'Enter your last name'
        },
        'phone': {
            'name': 'phone',
            'description': 'Phone Number:',
            'placeholder': 'Enter your phone number'
        },
        'email': {
            'name': 'email',
            'description': 'Email Address:',
            'placeholder': 'Enter your email address'
        },
    }

    departments = [
        {'id': 'HR', 'name': 'Human Resources'},
        {'id': 'IT', 'name': 'Information Technology'},
        {'id': 'Finance', 'name': 'Finance'},
        {'id': 'Marketing', 'name': 'Marketing'},
        {'id': 'Sales', 'name': 'Sales'}
    ]



    # Logging debug message that states the template is being rendered
    logger.debug('Template is being rendered')
    # Render Jinja template
    return render_template('register.j2', fields=fields, departments=departments)
    ##env = Environment(loader=FileSystemLoader('.'))
    ##template = env.get_template('register.j2')

# Add Flask route that lets user post form data
@app.route('/register', methods=['POST'])
def register():
    # Get form data
    firstname = request.form.get('firstname', '')
    lastname = request.form.get('lastname', '')
    phone = request.form.get('phone', '')
    email = request.form.get('email', '')
    department = request.form.get('department', '')

    # Logging debug message that displays the collected form data
    logger.debug(f'Form data successfully collected. firstname: {firstname}, lastname: {lastname}, phone: {phone}, email: {email}, department: {department}')
    # Define email regex
    email_regex = r'^\w+@\w+(\.\w+){1,2}$'
    # Validate Email. If validation fails, call the error function and include an error message.
    if not re.match(email_regex, email):
        message = "Invalid email format. Please enter a valid email (e.g., user@domain.com)."
        logger.error(f'Incorrect Email. Please provide a valid email: {email}')
        return redirect(url_for('error', message=message))
    # Logging error message that states the incorrect email.
    ##logger.error(f'Incorrect Email. Please provide a valid email: {email}')


    # Define phone regex
    phone_regex = r'^\d{10}$'
    # Validate Phone. If validation fails, call the error function and include an error message.
    if not re.match(phone_regex, phone):
            message = "Invalid phone number. Please enter a valid phone number"
            logger.error(f'Incorrect phone number. Please provide a valid phone number: {phone}')
            return redirect(url_for('error', message=message))
    # Logging error message that states the incorrect phone number.
    ##logger.error(f'Invalid phone number. Please enter a valid phone number: {phone}')
    # Logging info message that states the user is registered successfully. (This is instead of performing a registration action)
    logger.info(f'User {firstname} {lastname} registered successfully')

    #call save_user function to save user's registration to database useing the psycopg2 library. Insert user data into the users table
    save_user(firstname, lastname, phone, email, department)
    # If all inputs are valid, redirect to root/index
    return redirect(url_for('index',))
    
DB_CONFIG = {
    'host': '127.0.0.1',
    'port': 5432,
    'dbname': 'flask_db',
    'user': 'dpu',
    'password': 'csec380480',
}

def save_user(firstname, lastname, phone, email, department):
    conn = psycopg2.connect(**DB_CONFIG)
    with conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO users (first_name, last_name, phone_number, email_address, department) VALUES (%s, %s, %s, %s, %s)", (firstname, lastname, phone, email, department),)
    logger.debug(f'saved user data for {firstname} {lastname} to Postgres database')
    conn.close()

# Add a Flask route that displays an error if incorrect format is submitted
@app.route('/error', methods=['GET'])
def error():
    # Get error message from URL parameter
    message = request.args.get("message", "An error has occurred.")
    # Logging info message stating the error template has been rendered
    logger.info("Error template has been rendered")
    # Render error HTML code that displays error message from parameter
    return render_template("error.j2", message=message)
if __name__ == '__main__':
    # Logging info message that states the webserver is running
    logger.info('Web server is up and running')
    # Run webserver
    app.run(host="0.0.0.0", port=5000, debug=True)
    
