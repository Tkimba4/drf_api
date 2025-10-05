from rest_framework import serializers
from rest_framework.validators import UniqueValidator
from bleach import clean
from . import models



class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Category
        fields = '__all__'
        extra_kwargs = {
            'slug' : {'read_only' : True}
        }

class ListingSerializer(serializers.ModelSerializer):
    category = serializers.PrimaryKeyRelatedField(queryset=models.Category.objects.all())
    date = serializers.SerializerMethodField(method_name='dates')
    class Meta:
        model = models.Listing
        fields = '__all__'
        # exclude = ['create_at', 'update_at']
        depth = 1        
        extra_kwargs = {
            'slug' : {'read_only' : True} ,
            'name' : {'validators': [
                UniqueValidator(
                    queryset=models.Listing.objects.all(),
                    message='This listing name already exists.'
                )
            ]},    
            # 'date' : {'source': 'create_at', 'read_only': True}
        }
    def dates(self, obj:models.Listing ):
        return obj.create_at.strftime('%Y-%m-%d')

    def __init__(self, *arg, **kwargs):
        super().__init__(*arg, **kwargs)

        self.fields.pop('create_at', None)
        self.fields.pop('update_at', None)

    # def validate_price(self, value):
    #      if value < 2:
    #         raise serializers.ValidationError('Price should not be less than 2.0')
    #      return value  

    def validate(self, data):
        for name, value in data.items():
            if isinstance(value, str):
                data[name] = clean(value)
        if data['price'] < 2:
            raise serializers.ValidationError('Price should not be less than 2.0')
        return super().validate(data)