from django.urls import path
from . import views

urlpatterns = [
    path('', views.user_registration_view, name='user-register'),
    path('login/', views.user_login_view, name='user-login'),
    path('logout/', views.user_logout_view, name='user-logout'),
    path('home/', views.home_view, name='home'),
    path('create-group/', views.create_group_view, name='create-group'),
    path('group-details/<int:group_id>/', views.group_details_view, name='group-details'),
    
    path('add-member/<int:group_id>/', views.add_member_view, name='add-member'),
    path('add-expense/<int:group_id>/', views.add_expense_view, name='add-expense'),
    path('settle-expense/<int:expense_id>/', views.settle_expense_view, name='settle-expense'),
    # path('settle-expense-history/<int:group_id>/', views.settle_expense_history_view, name='settle-expense-history'),
    path('remove-member/<int:group_id>/<int:user_id>/', views.remove_member_view, name='remove-member'),
    path('delete-group/<int:group_id>/', views.delete_group_view, name='delete-group'),
]