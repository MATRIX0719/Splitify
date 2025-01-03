from django.db import models
from django.utils import timezone

# Create your models here.
class User(models.Model):
    username = models.CharField(max_length=100)
    email = models.EmailField(max_length=100 , unique=True)
    password = models.CharField(max_length=100)
    joined_date = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.username
    

class Group(models.Model):
    name = models.CharField(max_length=100)
    created_by=models.ForeignKey(User, on_delete=models.CASCADE)
    created_date = models.DateTimeField(default=timezone.now)

    def __str__(self):  
        return self.name
    

class GroupMember(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE)
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    added_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f'{self.user.username} in {self.group.name} at {self.added_at}'
    
class Expense(models.Model):
    group = models.ForeignKey(Group,on_delete=models.CASCADE)
    done_by = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.CharField(max_length=100)
    added_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f'{self.done_by.username} paid {self.amount} for {self.description} at {self.added_at}'
    
class ExpenseSplit(models.Model):
    expense = models.ForeignKey(Expense, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount_owned = models.DecimalField(max_digits=10, decimal_places=2)
    settled = models.BooleanField(default=False)

    def __str__(self):
        return f'{self.user.username} owned {self.amount_owned} for {self.expense.description} to {self.expense.done_by.username}' 


class Settlement(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE)
    from_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='from_user')
    to_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='to_user')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    settled_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f'{self.from_user.username} settled {self.amount} with {self.to_user.username} at {self.settled_at}'
    

class ActivityLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    activity = models.CharField(max_length=100)
    timestamp = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f'{self.user.username} {self.activity} at {self.timestamp}'

    