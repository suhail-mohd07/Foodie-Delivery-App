from django.urls import include, path

from . import views

urlpatterns = [
    path('', views.index),
    path('open_signup', views.open_signup, name='open_signup'),
    path('open_signin', views.open_signin, name='open_signin'),
    path('signup', views.signup, name='signup'),
    path('signin', views.signin, name='signin'),
    path('open_add_restaurant', views.open_add_restaurant, name='open_add_restaurant'),
    path('add_restaurant', views.add_restaurant, name='add_restaurant'),
    path('open_show_restaurant', views.open_show_restaurant, name='open_show_restaurant'),
    path('open_update_menu/<int:restaurant_id>', views.open_update_menu, name='open_update_menu'),
    path('update_menu/<int:restaurant_id>', views.update_menu, name='update_menu'),
    path('customer_restaurants/<str:username>', views.open_customer_restaurants, name='customer_restaurants'),
    path('view_menu/<int:restaurant_id>/<str:username>', views.view_menu, name='view_menu'),
    path('open_update_restaurant/<int:restaurant_id>', views.open_update_restaurant, name ='open_update_restaurant'),
    path('update_restaurant/<int:restaurant_id>', views.update_restaurant, name ='update_restaurant'),
    path('delete_restaurant/<int:restaurant_id>', views.delete_restaurant, name ='delete_restaurant'),
    path('view_cart/<str:username>', views.view_cart, name='view_cart'),
    path('add_to_cart/<int:item_id>/<str:username>', views.add_to_cart, name='add_to_cart'),
    path('checkout/<str:username>/',views.checkout, name='checkout'),
    path('place_order/<str:username>', views.place_order, name='place_order'),
    path('order_success/<int:order_id>/<str:username>', views.order_success, name='order_success'),
    path('payment_success/<str:username>/', views.payment_success, name='payment_success'),

]
