from django.urls import path

from .views import (
    CategoryDetailAPIView,
    CategoryListCreateAPIView,
    ProductDetailAPIView,
    ProductListCreateAPIView,
    ProductWithReviewsAPIView,
)

urlpatterns = [
    path("", ProductListCreateAPIView.as_view()),
    path("<int:id>/", ProductDetailAPIView.as_view()),
    path("categories/", CategoryListCreateAPIView.as_view()),
    path("categories/<int:id>/", CategoryDetailAPIView.as_view()),
    path("reviews/", ProductWithReviewsAPIView.as_view()),
]
