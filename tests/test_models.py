from models import User




def test_user_password_hashing():
    user = User(username='testuser')
    password = 'testpassword'
    user.set_password(password)

    assert user.password_hash != password  # Ensure the password is hashed
    assert user.check_password(password)  # Ensure the password check works
    assert not user.check_password('wrongpassword')  # Ensure wrong password check fails