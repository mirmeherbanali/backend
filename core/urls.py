from django.urls import path
from .views import *

urlpatterns = [
    path('categories/', CategoryListView.as_view()),
    path('timeslots/create/', TimeSlotCreateView.as_view()),
    path('calendar/', WeeklyCalendarView.as_view()),
    path('book/', BookSlotView.as_view()),
    path('unsubscribe/<int:pk>/', UnsubscribeSlotView.as_view()),
    path('admin/timeslots/', AdminTimeSlotListView.as_view()),
    path('preferences/', UserPreferenceView.as_view()),

]
