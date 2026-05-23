from urllib import request

from django.shortcuts import render, redirect
from .models import Product, Contact, Orders, OrderUpdate
from math import ceil
from django.http import HttpResponse
from django.contrib import messages
import json
from django.views.decorators.csrf import csrf_exempt
from .paytm import checksum
MERCHANT_KEY = 'abcdefghijklmnop'


# HOME PAGE

def index(request):

    products = Product.objects.all()

    allprods = []

    catprods = Product.objects.values('category', 'product_id')

    cats = {item['category'] for item in catprods}

    for cat in cats:

        prod = Product.objects.filter(category=cat)

        n = len(prod)

        nslides = ceil(n / 4)

        allprods.append([prod, range(1, nslides), nslides])

    params = {'allprods': allprods}

    return render(request, 'shop/index.html', params)
def searchMatch(query, item):

    if query in item.desc.lower() or query in item.product_name.lower() or query in item.category.lower():

        return True

    else:

        return False
def search(request):
     query=request.GET.get('search')
     products = Product.objects.all()

     allprods = []

     catprods = Product.objects.values('category', 'product_id')

     cats = {item['category'] for item in catprods}

     for cat in cats:

         prodtemp = Product.objects.filter(category=cat)
         prod=[item for item in prodtemp if searchMatch(query, item)]

         n = len(prod)

         nslides = ceil(n / 4)
         if len(prod) != 0:
             allprods.append([prod, range(1, nslides), nslides])

     params = {'allprods': allprods, 'query': query}
     if len(allprods) == 0 or len(query) < 4:
         messages.warning(request,"No search results found! Please make sure to enter relevant search query")

     return render(request, 'shop/search.html', params)


     



# ABOUT PAGE

def about(request):

    return render(request, 'shop/about.html')



# CONTACT PAGE

def contact(request):

    if request.method == "POST":

        Contact.objects.create(

            name=request.POST.get('name'),

            email=request.POST.get('email'),

            phone=request.POST.get('phone'),

            message=request.POST.get('message')

        )

        messages.success(
            request,
            "Your message has been sent successfully!"
        )

        return redirect('contact')

    return render(request, 'shop/contact.html')



# TRACKER PAGE

def tracker(request):

    if request.method == "POST":

        OrderId = request.POST.get('OrderId', '')

        email = request.POST.get('email', '')

        try:

            order = Orders.objects.filter(
                order_id=OrderId,
                email=email
            )

            if len(order) > 0:

                updates = []

                update = OrderUpdate.objects.filter(
                    order_id=OrderId
                )

                for item in update:

                    updates.append({

                        'text': item.update_desc,

                        'time': item.timestamp

                    })

                response = json.dumps({

                    "status": "success",

                    "updates": updates,

                    "itemsJson": order[0].items_json

                }, default=str)

                return HttpResponse(response)

            else:

                return HttpResponse(
                    '{"status":"noitem"}'
                )

        except Exception as e:

            return HttpResponse(
                '{"status":"error"}'
            )

    return render(request, 'shop/tracker.html')







# PRODUCT VIEW

def prodView(request, myid):

    product = Product.objects.filter(
        product_id=myid
    )[0]

    return render(

        request,

        'shop/prodView.html',

        {'product': product}

    )



# CHECKOUT PAGE

def checkout(request):

    if request.method == "POST":

        items_json = request.POST.get('itemsJson', '')

        name = request.POST.get('name', '')

        amount = int(float(request.POST.get('amount')))

        email = request.POST.get('email', '')

        address = request.POST.get('address', '') + \
                  " " + request.POST.get('address2', '')

        city = request.POST.get('city', '')

        state = request.POST.get('state', '')

        zip_code = request.POST.get('zip_code', '')

        phone = request.POST.get('phone', '')



        order = Orders.objects.create(

            items_json=items_json,

            name=name,

            amount=amount,

            email=email,

            address=address,

            city=city,

            state=state,

            zip_code=zip_code,

            phone=phone

        )



        update = OrderUpdate(

            order_id=order.order_id,

            update_desc="The order has been placed"

        )

        update.save()



        param_dict = {

            'MID': 'WorldP64425807474247',

            'ORDER_ID': str(order.order_id),

            'TXN_AMOUNT': str(amount),

            'CUST_ID': email,

            'INDUSTRY_TYPE_ID': 'Retail',

            'WEBSITE': 'WEBSTAGING',

            'CHANNEL_ID': 'WEB',

            'CALLBACK_URL': 'http://127.0.0.1:8000/shop/handleRequest/'

        }



        param_dict['CHECKSUMHASH'] = checksum.generateSignature(

            param_dict,
            MERCHANT_KEY

        )



        return render(

            request,

            'shop/paytm.html',

            {'param_dict': param_dict}

        )



    return render(request, 'shop/checkout.html')
    # return render(request, 'shop/checkout.html')
@csrf_exempt
def handleRequest(request):

    form = request.POST

    response_dict = {}

    paytm_checksum = ""

    for i in form.keys():

        response_dict[i] = form[i]

        if i == 'CHECKSUMHASH':

            paytm_checksum = form[i]

    verify = checksum.verifySignature(

        response_dict,
        MERCHANT_KEY,
        paytm_checksum

    )

    if verify:

        if response_dict['RESPCODE'] == '01':

            print('Order Successful')

        else:

            print('Order Failed: ' +
                  response_dict['RESPMSG'])

    return render(

        request,

        'shop/paymentstatus.html',

        {'response': response_dict}

    )