from django.contrib import admin
from .models import User,Group,GroupMember,Expense,ExpenseSplit,Settlement,ActivityLog

# Register your models here.
admin.site.register(User)
admin.site.register(Group)
admin.site.register(GroupMember)
admin.site.register(Expense)
admin.site.register(ExpenseSplit)
admin.site.register(Settlement)
admin.site.register(ActivityLog)