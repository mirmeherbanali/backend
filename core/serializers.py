from rest_framework import serializers
from .models import Category, TimeSlot, Booking, UserPreference

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


class TimeSlotSerializer(serializers.ModelSerializer):
    category_name = serializers.ReadOnlyField(source='category.name')
    booked_user = serializers.SerializerMethodField()

    class Meta:
        model = TimeSlot
        fields = '__all__'

    def get_booked_user(self, obj):
        try:
            booking = Booking.objects.get(timeslot=obj)
            return booking.user.username
        except Booking.DoesNotExist:
            return None



class BookingSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField()
    timeslot = TimeSlotSerializer(read_only=True)

    class Meta:
        model = Booking
        fields = '__all__'

class UserPreferenceSerializer(serializers.ModelSerializer):
    categories = serializers.PrimaryKeyRelatedField(many=True, read_only=True)

    class Meta:
        model = UserPreference
        fields = ['id', 'categories']


class AdminSlotSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    booked_user_name = serializers.SerializerMethodField()
    booked_user_email = serializers.SerializerMethodField()

    class Meta:
        model = TimeSlot
        fields = [
            'id',
            'start_time',
            'end_time',
            'category',
            'category_name',
            'is_booked',
            'booked_user_name',
            'booked_user_email',
        ]

    def get_booked_user_name(self, obj):
        booking = Booking.objects.filter(timeslot=obj).select_related('user').first()
        if booking:
            return booking.user.get_full_name() or booking.user.username
        return None

    def get_booked_user_email(self, obj):
        booking = Booking.objects.filter(timeslot=obj).select_related('user').first()
        if booking:
            return booking.user.email
        return None
