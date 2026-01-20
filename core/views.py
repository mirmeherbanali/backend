from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone
from datetime import timedelta
from .models import Category, TimeSlot, Booking, UserPreference
from .serializers import *
from .permissions import IsAdmin

class CategoryListView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]

class TimeSlotCreateView(generics.CreateAPIView):
    queryset = TimeSlot.objects.all()
    serializer_class = TimeSlotSerializer
    # permission_classes = [IsAuthenticated, IsAdmin]

class WeeklyCalendarView(generics.ListAPIView):
    serializer_class = TimeSlotSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        week_start = self.request.query_params.get('start')
        if not week_start:
            week_start = timezone.now().date()
        else:
            week_start = timezone.datetime.strptime(week_start, "%Y-%m-%d").date()

        week_end = week_start + timedelta(days=7)

        qs = TimeSlot.objects.filter(start_time__date__gte=week_start,
                                     start_time__date__lt=week_end)

        try:
            pref = UserPreference.objects.get(user=self.request.user)
            qs = qs.filter(category__in=pref.categories.all())
        except UserPreference.DoesNotExist:
            pass

        return qs



class BookSlotView(generics.CreateAPIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        timeslot_id = request.data.get('timeslot_id')
        try:
            slot = TimeSlot.objects.get(id=timeslot_id)
        except TimeSlot.DoesNotExist:
            return Response({"error": "Slot not found"}, status=404)

        if slot.is_booked:
            return Response({"error": "Slot already booked"}, status=400)
        
        if Booking.objects.filter(user=request.user).exists():
            return Response({"error": "User already has a booking"}, status=400)
  

        Booking.objects.create(user=request.user, timeslot=slot)
        slot.is_booked = True
        slot.save()

        return Response({"message": "Booked successfully"})

    
class UnsubscribeSlotView(generics.DestroyAPIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        try:
            booking = Booking.objects.get(timeslot_id=pk, user=request.user)
        except Booking.DoesNotExist:
            return Response({"error": "Not found"}, status=404)

        booking.timeslot.is_booked = False
        booking.timeslot.save()
        booking.delete()

        return Response({"message": "Unsubscribed"})
    
class UserPreferenceView(generics.RetrieveAPIView, generics.CreateAPIView, generics.UpdateAPIView):
    serializer_class = UserPreferenceSerializer
    permission_classes = [IsAuthenticated]

    def get(self, request):
        pref, created = UserPreference.objects.get_or_create(user=request.user)
        serializer = self.get_serializer(pref)
        return Response(serializer.data)

    def post(self, request):
        categories = request.data.get('categories')
        pref, created = UserPreference.objects.get_or_create(user=request.user)
        pref.categories.set(categories)
        return Response({"message": "Preferences saved"})
    

class AdminTimeSlotListView(generics.ListAPIView):
    queryset = TimeSlot.objects.all()
    serializer_class = AdminSlotSerializer

