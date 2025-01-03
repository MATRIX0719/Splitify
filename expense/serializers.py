from rest_framework import serializers
from .models import User,Group,GroupMember,Expense,ExpenseSplit,Settlement,ActivityLog
from django.contrib.auth.hashers import make_password

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def create(self, validated_data):
        validated_data['password'] = make_password(validated_data['password'])
        user = User.objects.create(**validated_data)
        return user
    


class GroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = ['id', 'name', 'created_by', 'created_date']
        read_only_fields = ['created_by', 'created_date']

    def create(self, validated_data):
        validated_data['created_by'] = self.context['user']
        return super().create(validated_data)
        
    
class GroupMemberSerializer(serializers.ModelSerializer):
    class Meta:
        model = GroupMember
        fields = ['id', 'group', 'user', 'added_at']
        read_only_fields = ['added_at']

        def create(self, validated_data):
            group_id = validated_data['group']
            user_id = validated_data['user']
            group = Group.objects.get(id=group_id)
            user = User.objects.get(id=user_id)
            GroupMember.create(group=group, user=user)
            return super().create(validated_data) 
        

class ExpenseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Expense
        fields = ['id', 'group', 'done_by', 'amount', 'description', 'added_at']
        read_only_fields = ['added_at']

    def create(self, validated_data):
        
        group_id = validated_data['group']
        user_id = validated_data['done_by']
        amount = validated_data['amount']
        description = validated_data['description']
        # group = Group.objects.get(id=group_id)
        # user = User.objects.get(id=user_id)
        # Expense.create(group=group_id,done_by=user_id,amount=amount,description=description)
        # Expense.objects.create(group=group_id,done_by=user_id,amount=amount,description=description)
        return super().create(validated_data)
    
class ExpenseSplitSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExpenseSplit
        fields = ['id', 'expense', 'user', 'amount_owned']
        
    def create(self, validated_data):
        expense_id = validated_data['expense']
        user_id = validated_data['user']
        amount = validated_data['amount_owned']
        # expense = Expense.objects.get(id=expense_id)
        # user = User.objects.get(id=user_id)
        # ExpenseSplit.create(expense=expense_id,user=user_id,amount_owned=amount)
        return super().create(validated_data)
    


class SettlementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Settlement
        fields = ['id', 'group', 'from_user', 'to_user', 'amount', 'settled_at']
        read_only_fields = ['settled_at']
        
    def create(self, validated_data):
        group_id = validated_data['group']
        from_user = validated_data['from_user']
        to_user = validated_data['to_user']
        amount = validated_data['amount']

        return super().create(validated_data)
    
class ActivityLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ActivityLog
        fields = ['id', 'user', 'activity', 'timestamp']
        read_only_fields = ['timestamp']

    def create(self, validated_data):
        user_id = validated_data['user']
        activity = validated_data['activity']
        # user = User.objects.get(id=user_id)
        # ActivityLog.create(user=user,activity=activity)
        return super().create(validated_data)