from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
import razorpay

from Foodie import settings

from .models import Item, Order, OrderItem, Restaurant, User, Cart

def index(request):
    return render(request, "index.html")

def open_signup(request):
    return render(request, "signup.html")

def open_signin(request):
    return render(request, "signin.html")

def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')
        mobile = request.POST.get('mobile')
        address = request.POST.get('address')

        if User.objects.filter(email=email).exists():
            return HttpResponse("this email is already registered. Please use a different email")
        user = User(username=username, password=password, email=email, mobile=mobile, address=address)
        user.save()

        return render(request, 'signin.html')
    
    else:
        return HttpResponse("Invalid Response")

def signin(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password') 

    try:
        User.objects.get(username = username, password = password)
        if username == 'admin':
            return render(request, 'admin_home.html')
        else:
            restaurantList = Restaurant.objects.all()
            return render(request, 'customer_home.html', {"restaurantList" : restaurantList, "username": username})

    except:
        return render(request, 'fail.html')
        
def open_add_restaurant(request):
    return render(request, 'add_restaurant.html')


def add_restaurant(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        picture = request.POST.get('picture')
        cuisine = request.POST.get('cuisine')
        rating = request.POST.get('rating')
        
        try:
            Restaurant.objects.get(name = name)
            return HttpResponse("Duplicate restaurant!")
            
        except:
            Restaurant.objects.create(
                name = name,
                picture = picture,
                cuisine = cuisine,
                rating = rating,
            )
        restaurantList = Restaurant.objects.all()
        return render(request, 'show_restaurant.html',{"restaurantList" : restaurantList})

def open_show_restaurant(request):
    restaurantList = Restaurant.objects.all()
    return render(request, 'show_restaurant.html',{"restaurantList" : restaurantList})

def open_update_menu(request, restaurant_id):
    restaurant = Restaurant.objects.get(id = restaurant_id)
    itemList = restaurant.items.all()
    return render(request, 'update_menu.html',{"itemList" : itemList, "restaurant" : restaurant})


def update_menu(request, restaurant_id):
    restaurant = Restaurant.objects.get(id=restaurant_id)

    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        price = request.POST.get('price')
        vegeterian = request.POST.get('vegeterian') == 'true'
        picture = request.POST.get('picture')

        try:
            Item.objects.get(name=name, restaurant=restaurant)
        except Item.DoesNotExist:
            Item.objects.create(
                restaurant=restaurant,
                name=name,
                description=description,
                price=price,
                vegeterian=vegeterian,
                picture=picture,
            )

    itemList = restaurant.items.all().order_by('-id')

    return render(
        request,
        'update_menu.html',
        {
            "restaurant": restaurant,
            "itemList": itemList
        }
    )


def open_customer_restaurants(request, username):
    restaurantList = Restaurant.objects.all()
    return render(
    request,
    'customer_restaurants.html',
    {
        "restaurantList": restaurantList,
        "username": username
    }
)




def view_menu(request, restaurant_id, username):
    restaurant = Restaurant.objects.get(id=restaurant_id)
    itemList = restaurant.items.all()

    return render(
        request,
        'customer_menu.html',
        {
            "itemList": itemList,
            "restaurant": restaurant,
            "username": username
        }
    )


def open_update_restaurant(request,restaurant_id):
    restaurant = Restaurant.objects.get(id=restaurant_id)
    itemList = restaurant.items.all() 
    return render(request, 'update_restaurant.html', {"restaurant": restaurant})

def update_restaurant(request,restaurant_id):
    restaurant = Restaurant.objects.get(id=restaurant_id)
    if request.method == "POST":
        name = request.POST.get('name')
        picture = request.POST.get('picture')
        cuisine = request.POST.get('cuisine')
        rating = request.POST.get('rating')

        restaurant.name = name
        restaurant.picture = picture
        restaurant.cuisine = cuisine
        restaurant.rating = rating

        restaurant.save()


    restaurantList = Restaurant.objects.all() 
    return render(request, 'show_restaurant.html', {"restaurantList": restaurantList})

def delete_restaurant(request,restaurant_id):
    restaurant = Restaurant.objects.get(id=restaurant_id)
    restaurant.delete()

    restaurantList = Restaurant.objects.all() 
    return render(request, 'show_restaurant.html', {"restaurantList": restaurantList})


def add_to_cart(request, item_id, username):
    cart = request.session.get('cart', {})

    item = get_object_or_404(Item, id=item_id)

    if str(item_id) in cart:
        cart[str(item_id)]['qty'] += 1
    else:
        cart[str(item_id)] = {
            'name': item.name,
            'price': float(item.price),
            'qty': 1,
            'picture': item.picture
        }

    request.session['cart'] = cart
    return redirect(request.META.get('HTTP_REFERER'))


def view_cart(request, username):
    cart = request.session.get('cart', {})

    total = sum(item['price'] * item['qty'] for item in cart.values())

    return render(request, 'cart.html', {'cart': cart, 'total': total, 'username': username})



def place_order(request, username):
    cart = request.session.get('cart', {})

    if not cart:
        return redirect('customer_restaurants', username=username)

    total_amount = 0

    # calculate total
    for item in cart.values():
        total_amount += item['price'] * item['qty']

    # create order
    order = Order.objects.create(
        username=username,
        total_amount=total_amount
    )

    # create order items
    for item in cart.values():
        OrderItem.objects.create(
            order=order,
            item_name=item['name'],
            price=item['price'],
            qty=item['qty'],
            total=item['price'] * item['qty']
        )

    # clear cart
    request.session['cart'] = {}

    return redirect('order_success', order.id, username)


def order_success(request, order_id, username):
    order = Order.objects.get(id=order_id)
    items = order.items.all()

    return render(
        request,
        'order_success.html',
        {
            'order': order,
            'items': items,
            'username': username
        }
    )

def checkout(request, username):
    cart = request.session.get('cart', {})

    if not cart:
        return redirect('customer_restaurants', username=username)

    items = []
    total_amount = 0

    for item in cart.values():
        item_total = item['price'] * item['qty']
        total_amount += item_total

        items.append({
            'name': item['name'],
            'price': item['price'],
            'qty': item['qty'],
            'total': item_total
        })

    # Razorpay client
    client = razorpay.Client(
        auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
    )

    order = client.order.create({
        "amount": int(total_amount * 100),  # paise
        "currency": "INR",
        "payment_capture": 1
    })

    return render(request, 'checkout.html', {
        "items": items,                 # ✅ THIS WAS MISSING
        "total_amount": total_amount,   # ✅ MATCH TEMPLATE
        "order_id": order['id'],
        "razorpay_key": settings.RAZORPAY_KEY_ID,
        "username": username
    })


def payment_success(request, username):
    user = User.objects.get(username=username)

    return render(
        request,
        'payment_success.html',
        {
            'username': user.username,
            'address': user.address
        }
    )
