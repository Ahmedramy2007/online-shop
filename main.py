from flask import Flask, render_template, url_for, flash, redirect, request, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, current_user, logout_user, login_required
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, FloatField, SelectField, SubmitField
from wtforms.validators import DataRequired
from datetime import datetime
from flask_wtf.file import FileField, FileRequired
from werkzeug.security import generate_password_hash, check_password_hash
from flask_wtf.file import FileField, FileAllowed
from werkzeug.utils import secure_filename
import smtplib
import os
from email.mime.text import MIMEText
import random
import requests
from flask_mail import Mail, Message
from flask_wtf.csrf import CSRFProtect

# Initialize Flask app and configure settings
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Mail server configuration
app.config['MAIL_SERVER'] = 'smtp.example.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USERNAME'] = 'v2182531@gmail.com'
app.config['MAIL_PASSWORD'] = 'aiwp akxz onaw urzt'
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USE_SSL'] = False

# Define the API key and other constants
API_KEY = "ZXlKaGJHY2lPaUpJVXpVeE1pSXNJblI1Y0NJNklrcFhWQ0o5LmV5SmpiR0Z6Y3lJNklrMWxjbU5vWVc1MElpd2ljSEp2Wm1sc1pWOXdheUk2T1Rrd056WXhMQ0p1WVcxbElqb2lhVzVwZEdsaGJDSjkuRHpWVWtzSjdXbC0yMWtUNDVDSkg3RnhWSTdaRVVMRFo0Mzc4dGdKS29xcUd1REpYUk9mZG1wZ1R6bDQ0Q2Q4WEFTYlg5eU81NnNzWWxud2tNN3NrWkE="  # Replace with your actual Paymob API key
AUTH_TOKEN = "YOUR_AUTH_TOKEN_HERE"  # Replace with your actual Paymob authentication token
INTEGRATION_ID_DEFAULT = 4630756
INTEGRATION_ID_WALLET = 3376133
# Initialize components
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'
mail = Mail(app)

# File upload configurations
app.config['UPLOAD_FOLDER'] = 'path/to/upload/folder'
app.config['ALLOWED_EXTENSIONS'] = {'jpg', 'jpeg', 'png', 'gif'}




# Define User model
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    image_file = db.Column(db.String(20), nullable=False, default='default.jpg')
    password = db.Column(db.String(60), nullable=False)
    role = db.Column(db.String(10), nullable=False, default='buyer')
    is_admin = db.Column(db.Boolean, nullable=False, default=False)

    def __repr__(self):
        return f"User('{self.username}', '{self.email}', '{self.role}', '{self.is_admin}')"


# Define Product model with category and status
class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)  # New field for category
    image_file = db.Column(db.String(20), nullable=False, default='default.jpg')
    date_posted = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    status = db.Column(db.String(10), nullable=False, default='approved')  # New field for admin approval status

    def __repr__(self):
        return f"Product('{self.name}', '{self.price}', '{self.category}', '{self.status}')"


# Define CartItem model
class CartItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    product = db.relationship('Product', backref='cart_items')
    user = db.relationship('User', backref='cart_items')

    def __repr__(self):
        return f"CartItem('{self.product.name}', '{self.quantity}')"


# Create the database tables if they don't exist
with app.app_context():
    db.create_all()


# Define the user_loader function
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# Form for adding products
class ProductForm(FlaskForm):
    name = StringField('Product Name', validators=[DataRequired()])
    description = TextAreaField('Description', validators=[DataRequired()])
    price = FloatField('Price', validators=[DataRequired()])
    category = SelectField('Category',
                           choices=[('electronics', 'Electronics'), ('clothing', 'Clothing'), ('books', 'Books'),
                                    ('other', 'Other')], validators=[DataRequired()])
    image_file = FileField('Image', validators=[FileRequired()])  # Added for file upload
    submit = SubmitField('Add Product')


# Define routes

@app.route('/')
def landing():
    all_the_products=Product.query.all()

    return render_template('landing.html',all_products=all_the_products)


@app.route('/home')
def home():
    products = Product.query.all()
    return render_template('home.html', products=products)


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']  # Capture the selected role


        user = User(username=username, email=email, password=hashed_password, role=role)

        # Add logic to set certain users as admin manually
        if email == 'ahmedtohamy772007@gmail.com':  # Replace with your condition
            user.is_admin = True

        db.session.add(user)
        db.session.commit()
        flash('Your account has been created! You can now log in.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    if request.method == 'POST':
        print("iam here")
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash('Login successful!', 'success')
            return redirect(url_for('home'))
        else:
            flash('Login unsuccessful. Please check your email and password.', 'danger')
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))


@app.route('/add_product', methods=['GET', 'POST'])
@login_required
def add_product():
    form = ProductForm()
    if form.validate_on_submit():
        image_file = form.image_file.data
        if image_file:
            filename = secure_filename(image_file.filename)
            image_file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        else:
            filename = 'default.jpg'

        product = Product(name=form.name.data,
                          description=form.description.data,
                          price=form.price.data,
                          category=form.category.data,
                          image_file=filename,  # Save the filename
                          status='approved')  # Default status

        db.session.add(product)
        db.session.commit()
        flash('Product has been added!', 'success')
        return redirect(url_for('home'))

    return render_template('add_product.html', form=form)


@app.route('/approve_products')
@login_required
def approve_products():
    if not current_user.is_admin:
        flash('You are not authorized to approve products.', 'danger')
        return redirect(url_for('home'))

    products = Product.query.filter_by(status='pending').all()
    return render_template('approve_products.html', products=products)


@app.route('/approve_product/<int:product_id>')
@login_required
def approve_product(product_id):
    if not current_user.is_admin:
        flash('You are not authorized to approve products.', 'danger')
        return redirect(url_for('home'))

    product = Product.query.get_or_404(product_id)
    product.status = 'approved'
    db.session.commit()
    flash(f'{product.name} has been approved.', 'success')
    return redirect(url_for('approve_products'))


@app.route('/category/<string:category_name>')
def category_page(category_name):
    products = Product.query.filter_by(category=category_name, status='approved').all()
    return render_template(f'{category_name}.html', products=products)


@app.route('/cart')
@login_required
def cart():
    # Fetch all cart items for the current user
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()

    # Calculate the total price
    total_price = sum(item.product.price * item.quantity for item in cart_items)
    return render_template("cart.html",cart_items =cart_items ,total_price=total_price)


@app.route('/add_to_cart/<int:product_id>')
@login_required
def add_to_cart(product_id):
    existing_item = CartItem.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    if existing_item:
        existing_item.quantity += 1
    else:
        new_item = CartItem(product_id=product_id, user_id=current_user.id)
        db.session.add(new_item)
    db.session.commit()
    product = Product.query.get_or_404(product_id)
    flash('Item added to cart.', 'success')
    return redirect(url_for('category_page', category_name=product.category))

# Remove the duplicate route below:
# @app.route('/add_to_cart/<int:product_id>')
# @login_required
# def add_to_cart(product_id):
#     existing_item = CartItem.query.filter_by(user_id=current_user.id, product_id=product_id).first()
#     if existing_item:
#         existing_item.quantity += 1
#     else:
#         new_item = CartItem(product_id=product_id, user_id=current_user.id)
#         db.session.add(new_item)
#     db.session.commit()
#     flash('Item added to cart.', 'success')
#     return redirect(url_for('home'))


@app.route('/remove_from_cart/<int:cart_item_id>')
@login_required
def remove_from_cart(cart_item_id):
    item = CartItem.query.get_or_404(cart_item_id)
    if item.user_id != current_user.id:
        flash('You are not authorized to remove this item.', 'danger')
        return redirect(url_for('cart'))
    db.session.delete(item)
    db.session.commit()
    flash('Item removed from cart.', 'success')
    return redirect(url_for('cart'))


@app.route('/buy_item/<price>')
@login_required
def buy_item(price):
    item = CartItem.query.get_or_404(1)

    # Paymob Payment Integration
    PAYMOB_API_KEY = 'ZXlKaGJHY2lPaUpJVXpVeE1pSXNJblI1Y0NJNklrcFhWQ0o5LmV5SmpiR0Z6Y3lJNklrMWxjbU5vWVc1MElpd2ljSEp2Wm1sc1pWOXdheUk2T1Rrd056WXhMQ0p1WVcxbElqb2lhVzVwZEdsaGJDSjkuRHpWVWtzSjdXbC0yMWtUNDVDSkg3RnhWSTdaRVVMRFo0Mzc4dGdKS29xcUd1REpYUk9mZG1wZ1R6bDQ0Q2Q4WEFTYlg5eU81NnNzWWxud2tNN3NrWkE='
    PAYMOB_INTEGRATION_ID = '4630756'
    PAYMOB_IFRAME_ID = '862256'
    t = "https://accept.paymob.com/api/auth/tokens"

    data_token = {
        "api_key": PAYMOB_API_KEY
    }

    # Set the headers to specify JSON content
    headers = {
        "Content-Type": "application/json"
    }

    # Use requests.post with headers and JSON data
    response = requests.post(t, json=data_token, headers=headers)
    data = response.json()
    # token = data["token"]
    print(data)
    if not 1:
        flash('Failed to get Paymob authentication token.', 'danger')
        return redirect(url_for('cart'))
    auth_token=""
    # Register order
    order_registration_url = 'https://accept.paymobsolutions.com/api/ecommerce/orders'
    order_payload = {
        'auth_token': auth_token,
        'delivery_needed': 'false',
        'amount_cents': int(200 * 100),  # Convert to cents
        'currency': 'EGP',
        'items': [{
            'name': item.product.name,
            'amount_cents': int(item.product.price * 100),
            'quantity': item.quantity
        }]
    }
    order_response = requests.post(order_registration_url, json=order_payload)
    if order_response.status_code != 200:
        flash('Failed to register order with Paymob.', 'danger')
        return redirect(url_for('cart'))

    order_data = order_response.json()
    order_id = order_data.get('id')
    if not order_id:
        flash('Failed to get order ID from Paymob.', 'danger')
        return redirect(url_for('cart'))

    # Generate payment key
    payment_key_url = 'https://accept.paymobsolutions.com/api/acceptance/payment_keys'
    payment_key_payload = {
        'auth_token': auth_token,
        'amount_cents': int(item.product.price * 100),
        'expiration': 3600,
        'order_id': order_id,
        'billing_data': {
            'apartment': "NA",
            'email': current_user.email,
            'floor': "NA",
            'first_name': current_user.username,
            'street': "NA",
            'building': "NA",
            'phone_number': "NA",
            'shipping_method': "NA",
            'postal_code': "NA",
            'city': "NA",
            'country': "NA",
            'last_name': "NA",
            'state': "NA"
        },
        'currency': 'EGP',
        'integration_id': PAYMOB_INTEGRATION_ID
    }
    payment_key_response = requests.post(payment_key_url, json=payment_key_payload)
    if payment_key_response.status_code != 200:
        flash('Failed to generate payment key with Paymob.', 'danger')
        return redirect(url_for('cart'))

    payment_key = payment_key_response.json().get('token')
    if not payment_key:
        flash('Failed to get payment key from Paymob.', 'danger')
        return redirect(url_for('cart'))

    # Redirect to Paymob payment page using iframe
    return redirect(
        f"https://accept.paymobsolutions.com/api/acceptance/iframes/{862256}?payment_token={payment_key}")


@app.route('/success')
def success():
    flash('Payment completed successfully!', 'success')
    return redirect(url_for('home'))


@app.route('/cancel')
def cancel():
    flash('Payment was cancelled.', 'danger')
    return redirect(url_for('home'))
@app.route('/update_cart/<int:cart_item_id>', methods=['POST'])
def update_cart(cart_item_id):
    quantity = request.form.get('quantity')
    cart_item = CartItem.query.get(cart_item_id)
    if cart_item:
        cart_item.quantity = int(quantity)
        db.session.commit()
    return redirect(url_for('view_cart'))

@app.route('/checkout')
def checkout():
    # Implement checkout process here
    return render_template('checkout.html')


@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form['email']
        user = User.query.filter_by(email=email).first()
        if user:
            code = generate_verification_code()
            session['verification_code'] = code
            session['reset_email'] = email
            session['is_verified'] = False
            send_verification_email(email, code)
            flash('Verification code has been sent to your email.', 'info')
            return redirect(url_for('verify_code'))
        else:
            flash('Email not found. Please check and try again.', 'danger')
    return render_template('forgot_password.html')

@app.route('/verify_code', methods=['GET', 'POST'])
def verify_code():
    if request.method == 'POST':
        code = request.form['code']
        if code == session.get('verification_code'):
            session['is_verified'] = True
            flash('Verification successful. You can now reset your password.', 'success')
            return redirect(url_for('reset_password'))
        else:
            flash('Invalid verification code. Please try again.', 'danger')
    return render_template('verify_code.html')

@app.route('/reset_password', methods=['GET', 'POST'])
def reset_password():
    if not session.get('is_verified'):
        flash('Please verify your email first.', 'danger')
        return redirect(url_for('forgot_password'))

    if request.method == 'POST':
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        if password == confirm_password:
            email = session.get('reset_email')
            user = User.query.filter_by(email=email).first()
            if user:
                hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
                user.password = hashed_password
                db.session.commit()
                flash('Your password has been updated!', 'success')
                session.pop('is_verified', None)
                session.pop('reset_email', None)
                session.pop('verification_code', None)
                return redirect(url_for('login'))
            else:
                flash('User not found.', 'danger')
        else:
            flash('Passwords do not match.', 'danger')
    return render_template('reset_password.html')

def send_verification_email(to_email, code):
    msg = Message('Password Reset Verification Code',
                  sender=app.config['MAIL_USERNAME'],
                  recipients=[to_email])
    msg.body = f'Your verification code is: {code}'

    try:
        mail.send(msg)
        print("Email sent successfully")
    except Exception as e:
        print(f"Failed to send email: {e}")

def generate_verification_code():
    return str(random.randint(100000, 999999))
@app.route('/electronics')
def electronics():
    products = Product.query.filter_by(category='electronics', status='approved').all()
    return render_template('electronics.html')

@app.route('/computing')
def computing():
    products = Product.query.filter_by(category='computing', status='approved').all()
    return render_template('computing.html')

@app.route('/sporting_goods')
def sporting_goods():
    products = Product.query.filter_by(category='sporting_goods', status='approved').all()
    return render_template('sporting_goods.html')

@app.route('/gaming')
def gaming():
    products = Product.query.filter_by(category='gaming', status='approved').all()
    return render_template('gaming.html')

@app.route('/automobile')
def automobile():
    products = Product.query.filter_by(category='automobile', status='approved').all()
    return render_template('automobile.html')

@app.route('/garden_and_outdoors')
def garden_and_outdoors():
    products = Product.query.filter_by(category='garden_and_outdoors', status='approved').all()
    return render_template('garden_and_outdoors.html')

@app.route('/books')
def books():
    products = Product.query.filter_by(category='books', status='approved').all()
    return render_template('books.html')

@app.route('/movies_and_music')
def movies_and_music():
    products = Product.query.filter_by(category='movies_and_music', status='approved').all()
    return render_template('movies_and_music.html')

@app.route('/musical_instruments')
def musical_instruments():
    products = Product.query.filter_by(category='musical_instruments', status='approved').all()
    return render_template('musical_instruments.html')

@app.route('/industrial_and_scientific')
def industrial_and_scientific():
    products = Product.query.filter_by(category='industrial_and_scientific', status='approved').all()
    return render_template('industrial_and_scientific.html')

@app.route('/pet_supplies')
def pet_supplies():
    products = Product.query.filter_by(category='pet_supplies', status='approved').all()
    return render_template('pet_supplies.html')

@app.route('/supermarket')
def supermarket():
    products = Product.query.filter_by(category='supermarket', status='approved').all()
    return render_template('supermarket.html')

@app.route('/fashion')
def fashion():
    products = Product.query.filter_by(category='fashion', status='approved').all()
    return render_template('fashion.html')

@app.route('/health_and_beauty')
def health_and_beauty():
    products = Product.query.filter_by(category='health_and_beauty', status='approved').all()
    return render_template('health_and_beauty.html')

@app.route('/phones_and_tablets')
def phones_and_tablets():
    products = Product.query.filter_by(category='phones_and_tablets', status='approved').all()
    return render_template('phones_and_tablets.html')

@app.route('/home_and_office')
def home_and_office():
    products = Product.query.filter_by(category='home_and_office', status='approved').all()
    return render_template('home_and_office.html')

@app.route('/appliances')
def appliances():
    products = Product.query.filter_by(category='appliances', status='approved').all()
    return render_template('appliances.html')
    # Entry point to run the app
if __name__ == '__main__':
    app.run(debug=True)