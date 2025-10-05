from django.shortcuts import render
from django.core.paginator import Paginator, EmptyPage
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import IsAuthenticated 
from rest_framework.throttling import UserRateThrottle, AnonRateThrottle 
from rest_framework import viewsets

from . import models, serializers
# from . import serializers


@api_view()
@permission_classes([IsAuthenticated])
@throttle_classes([UserRateThrottle])
def manager(request):
    if request.user.groups.filter(name='Manager').exists():
        return Response({'message': 'Auth, World!'})
    return Response({'message': 'Vous n\'avez pas les droits necessaires.'}, status=403)


@api_view()
@throttle_classes([AnonRateThrottle])
def limited(request):
    return Response({'message': 'This is a rate-limited endpoint.'})


@api_view()
@permission_classes([IsAuthenticated])
def auth(request):
    return Response({'message': 'Auth, World!'})


@api_view(['GET'])
def home(request):
    return Response({'message': 'Hello, World!'})
# Create your views here.

@api_view()
def inu(request):
    print("'here0'")

    m = models.Listing.objects.raw('SELECT id FROM api_listing')
    s = serializers.ListingSerializer(m, many=True)
    return Response(s.data)

@api_view(['GET', 'POST'])
def listings(request):
    if request.method == 'GET':
        listings = models.Listing.objects.select_related().all()
        # Filtering
        per_page = request.query_params.get('per_page', 2)
        page = request.query_params.get('page', 1)
        category = request.query_params.get('category')
        price = request.query_params.get('price')
        search = request.query_params.get('search')
        ordering = request.query_params.get('ordering')
        if category:
            listings = listings.filter(category__id=category)
        if price:
            listings = listings.filter(price__lte=price)
        if search:
            listings = listings.filter(name__icontains=search)
        if ordering:
            orderings = ordering.split(',')

            listings = listings.order_by(*orderings)
        paginator = Paginator(listings, per_page)
        try:
            listings = paginator.page(page)
        except EmptyPage:
            listings = []

        serializer = serializers.ListingSerializer(listings, many=True)
        return Response(serializer.data)
        

    elif request.method == 'POST':
        serializer = serializers.ListingSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = models.Category.objects.all()
    serializer_class = serializers.CategorySerializer

class ListingViewSet(viewsets.ModelViewSet):
    throttle_classes = [UserRateThrottle, AnonRateThrottle]

    queryset = models.Listing.objects.select_related().all()
    serializer_class = serializers.ListingSerializer 
    ordering_fields = ['name']
    search_fields = ['category__name']