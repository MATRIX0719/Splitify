from django.shortcuts import render,redirect
from django.http import HttpResponse
from .models import User,Group,GroupMember,Expense,ExpenseSplit,Settlement,ActivityLog
from .serializers import UserSerializer, GroupSerializer,GroupMemberSerializer,ExpenseSerializer,ExpenseSplitSerializer,SettlementSerializer,ActivityLogSerializer
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import authenticate,login
from django.contrib.auth.hashers import make_password,check_password
from django.views.decorators.csrf import csrf_protect,csrf_exempt

# Create your views here.

def user_registration_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')   
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if User.objects.filter(email=email).exists():
            return render(request, 'error.html', {'error_message': 'Email already exists'})
            

        if User.objects.filter(username=username).exists():
            return render(request, 'error.html', {'error_message': 'Username already exists'})
            

        if password != confirm_password:
            return render(request, 'error.html', {'error_message': 'Passwords do not match'})
        
        data={
            'username': username,
            'email': email,
            'password': password
        }
        serializer = UserSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            send_mail(
                'Registration Successful',
                'You have successfully registered to Splitify',
                settings.EMAIL_HOST_USER,
                [email],
                fail_silently=False
            )
            return redirect('user-login')
        else:
            errors = serializer.errors
            return render(request, 'register.html', {'errors': errors})


    if request.method == 'GET':
        return render(request, 'register.html')
    

def user_login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = User.objects.filter(email=email).first()

        if not user:
            return render(request, 'error.html', {'error_message': 'User not found,Please register'})
        if check_password(password,user.password):
            request.session['user_id'] = user.id
            request.session['username'] = user.username
            
            return redirect('home')
        else:
            return render(request, 'error.html', {'error_message': 'Incorrect Password'})
        
    elif request.method == 'GET':
        return render(request, 'login.html')
    

def user_logout_view(request):
    print(request.session['user_id'])
    request.session.flush()
    return redirect('user-login')

def home_view(request):
    if not request.session.get('user_id'):
        return redirect('user-login')
    user = User.objects.get(id=request.session['user_id'])
    # user_groups = Group.objects.filter(created_by=user)
    user_groups = GroupMember.objects.filter(user=user)
    activity = ActivityLog.objects.filter(user=user).order_by('-timestamp').values_list('activity', flat=True)
    # print(activity)
    #insted of username in activities replace with you
    

    
    return render(request, 'home.html', {'user_groups': user_groups, 'activities': activity})


def create_group_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        data = {
            'name': name,
        }
        if Group.objects.filter(name=name).exists():
            return render(request, 'error.html', {'error_message': 'Group already exists,please choose another name'})
            
        user = User.objects.get(id=request.session['user_id'])
        serializer = GroupSerializer(data=data, context={'user':user })
        if serializer.is_valid():
            serializer.save()
            data = {
                'group': serializer.data['id'],
                'user': request.session['user_id']
            }
            serializer = GroupMemberSerializer(data=data)
            if serializer.is_valid():
                serializer.save()
                data ={
                    'user':request.session['user_id'],
                    'activity':f"{request.session['username']} created Group {name}",
                }
                serializer = ActivityLogSerializer(data=data)
                if serializer.is_valid():
                    serializer.save()
                    return redirect('home')
            return redirect('home')
        else:
            errors = serializer.errors
            return render(request, 'create_group.html', {'errors': errors})

    
    if request.method == 'GET':
        user = User.objects.get(id=request.session['user_id'])
        # user_groups = Group.objects.filter(created_by=user)
        user_groups = GroupMember.objects.filter(user=user)
        return render(request, 'create_group.html', {'user_groups': user_groups})
    

def group_details_view(request, group_id):
    if not request.session.get('user_id'):
        return redirect('user-login')
    #if group does not exist
    if not Group.objects.filter(id=group_id).exists():
            return render(request, 'error.html', {'error_message': 'Group does not exist'})
        
    group = Group.objects.get(id=group_id)
    
    members = GroupMember.objects.filter(group=group)
    if not members.filter(user=request.session['user_id']).exists():
            return render(request, 'error.html', {'error_message': 'You are not a member of this group'})
    # expenses = Expense.objects.filter(group=group)
    expenses = ExpenseSplit.objects.filter(expense__group=group, settled=False)
    # print(group.id)
    settled_history = Settlement.objects.filter(group=group).order_by('-settled_at')
    user_groups = GroupMember.objects.filter(user=request.session['user_id'])
    return render(request, 'group_details.html', {'loggedin_user': request.session['username'],'group': group, 'members': members, 'expenses': expenses, 'settled_history': settled_history, 'user_groups': user_groups})
    
@csrf_exempt
def add_member_view(request, group_id):
    
    if request.method == 'POST':
        email = request.POST.get('email')
        username = request.POST.get('username')
        group = Group.objects.get(id=group_id)
        user = User.objects.filter(email=email, username=username).first()
        if not user:
            return render(request, 'error.html', {'error_message': 'User not found'})
            
        elif GroupMember.objects.filter(group=group,user=user).exists():
            return render(request, 'error.html', {'error_message': 'User is already a member of this group'})
    
            

        print(email)
        print(user)
        print(group)
        data = {
            'group': group.id,
            'user': user.id
        }
        
        serializer = GroupMemberSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            data = {
                'user':request.session['user_id'],
                'activity':f"{request.session['username']} added {user.username} to {group.name}",
            }
            serializer = ActivityLogSerializer(data=data)
            if serializer.is_valid():
                serializer.save()
                return redirect('group-details', group_id=group_id)
            # return redirect('group-details', group_id=group_id)
        else:
            errors = serializer.errors
            print(errors)
            return HttpResponse(errors)
        
    return HttpResponse(email)

@csrf_exempt
def add_expense_view(request, group_id):
    if request.method == 'POST':
        split_between = request.POST.getlist('split_between')
        if len(split_between) == 0:
            return render(request, 'error.html', {'error_message': 'split_between field is required'})
            
        # Fetch details from the POST request
        description = request.POST.get('description')
        user = User.objects.get(id=request.session['user_id'])  # Logged-in user
        amount = float(request.POST.get('amount'))  # Convert to float
        group = Group.objects.get(id=group_id)  # Group object
        # if len(split_between) == 0:
        #     KeyError("split_between field is required")

        # Data for the Expense serializer
        data = {
            'group': group.id,
            'done_by': user.id,  # Logged-in user as 'done_by'
            'amount': amount,
            'description': description
        }

        # Validate and save the Expense
        serializer = ExpenseSerializer(data=data)
        if serializer.is_valid():
            expense = serializer.save()  # Save the expense instance
            data = {
                'user':request.session['user_id'],
                'activity':f"{request.session['username']} added expense {description} to {group.name}",
            }
            serializer = ActivityLogSerializer(data=data)
            if serializer.is_valid():
                serializer.save()

            # Get the list of user IDs from the split_between field
            
            print(split_between)
            split_amount = round(amount / len(split_between))  # Calculate split amount

            # Loop through each user ID in split_between
            for member_id in split_between:
                try:
                    print(f"Processing member ID: {member_id}")
                    if member_id == str(user.id):  # Skip the logged-in user
                        continue
                    member = User.objects.get(id=int(member_id))  # Fetch user instance

                    # Data for ExpenseSplit serializer
                    split_data = {
                        'expense': expense.id,  # Saved expense instance ID
                        'user': member.id,      # Current user in the loop
                        'amount_owned': split_amount
                    }

                    # Validate and save the ExpenseSplit entry
                    serializerExpenseSplit = ExpenseSplitSerializer(data=split_data)
                    if serializerExpenseSplit.is_valid():
                        serializerExpenseSplit.save()
                        print(f"ExpenseSplit saved for user {member.username}")
                    else:
                        print(f"ExpenseSplit validation errors: {serializerExpenseSplit.errors}")

                except User.DoesNotExist:
                    print(f"User with ID {member_id} does not exist.")
                except Exception as e:
                    print(f"An error occurred: {e}")

            # Redirect to the group details page after successful save
            return redirect('group-details', group_id=group_id)

        else:
            # If the Expense serializer is invalid, return errors
            print(f"Expense serializer errors: {serializer.errors}")
            return HttpResponse(serializer.errors, status=400)

    # Handle invalid request methods
    return HttpResponse("Invalid request method.", status=405)



def settle_expense_view(request, expense_id):
    expense = ExpenseSplit.objects.get(id=expense_id)
    data = {
        'group': expense.expense.group.id,
        'from_user': expense.user.id,
        'to_user': expense.expense.done_by.id,
        'amount': expense.amount_owned
    }
    serializer = SettlementSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
        expense.settled = True
        expense.save()
        
        return redirect('group-details', group_id=expense.expense.group.id)
    else:
        errors = serializer.errors
        return HttpResponse(errors)
    



def remove_member_view(request, group_id, user_id):
    group = Group.objects.get(id=group_id)
    user = User.objects.get(id=user_id)
    created_by = group.created_by
    if created_by.id != request.session['user_id']:
            return render(request, 'error.html', {'error_message': 'It is not your group, you cannot remove members'})
        
    if user.id == request.session['user_id']:
            return render(request, 'error.html', {'error_message': 'You cannot remove yourself, delete the group instead'})
    GroupMember.objects.filter(group=group, user=user).delete()
    data = {
        'user':request.session['user_id'],
        'activity':f"{request.session['username']} removed {user.username} from {group.name}",
    }
    serializer = ActivityLogSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
    return redirect('group-details', group_id=group_id)


def delete_group_view(request, group_id):
    group = Group.objects.get(id=group_id)
    created_by = group.created_by
    if created_by.id != request.session['user_id']:
        return render(request, 'error.html', {'error_message': 'It is not your group, you cannot delete it'})

    group.delete()
    data={
        'user':request.session['user_id'],
        'activity':f"{request.session['username']} deleted {group.name}",
    }
    serializer = ActivityLogSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
    return redirect('home')