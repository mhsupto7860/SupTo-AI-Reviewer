def get_user_email(user):
    # Bug: this crashes when user is None.
    return user.email.lower()


def calculate_discount(price, percent):
    # Bug: no validation; negative prices and discounts above 100 are accepted.
    return price * (1 - percent / 100)
