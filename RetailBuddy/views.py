from django.shortcuts import redirect,render
from django.db import connection
from django.template.loader import get_template
from xhtml2pdf import pisa
from django.http import FileResponse
import os
from django.conf import settings
from num2words import num2words


def HomeView(request):
    invoice = {}
    sum = 0
    error = False

    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM `invoice`;")
        invoice = cursor.fetchall()

    if request.method == 'POST':
        barcode = request.POST.get('barcode')
        quantity = int(request.POST.get('quantity'))

        with connection.cursor() as cursor:
            cursor.execute("SELECT hsn FROM `invoice`;")
            row = cursor.fetchall()
            hsn_list = [i[0] for i in row]
        
        if int(barcode) in hsn_list:
            with connection.cursor() as cursor:
                cursor.execute("SELECT * FROM products WHERE barcode = %s",[barcode])
                row = cursor.fetchone()
                prodstock = int(row[2])
                amount = float(row[3]) + (float(row[5])/100*float(row[3])) + (int(row[4])/100*float(row[3]))
                tax = float(row[5])
                cursor.execute("SELECT * FROM invoice WHERE hsn = %s",[barcode])
                row = cursor.fetchone()
                updatedquan = row[4] + int(quantity)
                updateamou = amount * updatedquan
                updatetax = tax/100*updateamou
                if prodstock - updatedquan > 0 or prodstock - updatedquan == 0:
                    cursor.execute("UPDATE `invoice` SET `quantity` = %s,`amount` = %s,`tax` = %s WHERE (`hsn` = %s);",[updatedquan,updateamou,updatetax,barcode])
                else:
                    error = True
        
        
        else:
            with connection.cursor() as cursor:
                cursor.execute("SELECT * FROM `products` WHERE barcode = %s",[barcode])
                row = cursor.fetchone()

                barcode = row[0]
                itemname = row[1]
                stock = row[2]
                tax = float(row[5])
                price = float(row[3])
                profit = row[4]
                amount = (price + (tax/100*price) + (profit/100*price))*quantity
                tax = float(row[5])/100*amount
                if int(stock) > int(quantity) or int(stock) == int(quantity):
                    cursor.execute("INSERT INTO `invoice` VALUES (%s,%s,%s,%s,%s);",[barcode,itemname,tax,amount,quantity])
                else:
                    error = True
    
    
    with connection.cursor() as cursor:
        cursor.execute("SELECT amount FROM invoice")
        row = cursor.fetchall()
        amounts = [float(i[0]) for i in row]
    sum = 0
    for i in amounts:
        sum += i
    sum = round(sum,2)

    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM `invoice`;")
        invoice = cursor.fetchall()

    return render(request,'home.html',{"items":invoice,"Total":sum,"Error":error})

def AddView(request):
    add = False
    if request.method == "POST":
        barcode = request.POST.get("barcode")
        name = request.POST.get("itemname")
        stock = request.POST.get("stock")
        costprice = request.POST.get("costprice")
        profit = request.POST.get("profit")
        tax = request.POST.get("tax")

        with connection.cursor() as cursor:
            cursor.execute("INSERT INTO `products` VALUES (%s,%s,%s,%s,%s,%s);",[barcode,name,stock,costprice,profit,tax])
        if (cursor):
            add = True
    return render(request,'add.html',{"add":add})

def UpdateView(request):
    item = False
    update = False
    if request.method == "POST":
        if not request.POST.get("itemname"):
            barcode = request.POST.get("barcode")

            with connection.cursor() as cursor:
                cursor.execute("SELECT * FROM `products` WHERE barcode = %s",[barcode])
                row = cursor.fetchone()

            barcode = row[0]
            itemname = row[1]
            stock = row[2]
            costprice = row[3]
            profit = row[4]
            tax = row[5]

            item = {
                "barcode":barcode,
                "itemname":itemname,
                "stock":stock,
                "costprice":costprice,
                "profit":profit,
                "tax":tax
            }
        else:

            barcode = request.POST.get("barcode")
            itemname = request.POST.get("itemname")
            stock = request.POST.get("stock")
            costprice = request.POST.get("costprice")
            profit = request.POST.get("profit")
            tax = request.POST.get("tax")

            with connection.cursor() as cursor:
                cursor.execute("UPDATE `products` SET `name` = %s,`stock`=%s,`costprice` = %s,`profit` = %s, `tax` = %s WHERE (`barcode` = %s);",[itemname,stock,costprice,profit,tax,barcode])
            if cursor:
                update = True
    return render(request,'update.html',{"item":item,"update":update})

def DeleteView(request,id):
    barcode = id

    with connection.cursor() as cursor:
        cursor.execute("DELETE FROM invoice WHERE hsn = %s",[barcode])
    return redirect('HomeView')

def PrintView(request):
    file_path = os.path.join(settings.BASE_DIR, "static", "invoice.pdf")
    return FileResponse(open(file_path, "rb"), content_type="application/pdf")

def SaveView(request):
    # --- Generate the PDF normally ---
    with connection.cursor() as cursor:
        cursor.execute("SELECT hsn, itemname, quantity, tax, amount FROM invoice")
        rows = cursor.fetchall()

    items = []
    total_amount = 0

    for r in rows:
        items.append({
            'hsn': r[0],
            'itemname': r[1],
            'quantity': r[2],
            'tax': r[3],
            'amount': r[4],
        })
        total_amount += r[4]

    html = get_template('invoice_pdf.html').render({
        'items': items,
        'total_amount': total_amount,
        'company_name': "A1 Store Pvt. Ltd.",
    })

    # Generate PDF in memory
    pdf_path = "static/invoice.pdf"
    with open(pdf_path, "wb") as pdf_file:
        pisa.CreatePDF(html, dest=pdf_file)


    # --- Update stock & truncate ---
    with connection.cursor() as cursor:
        cursor.execute("SELECT hsn, quantity FROM invoice")
        rows = cursor.fetchall()

        for barcode, quantity in rows:
            cursor.execute("SELECT stock FROM products WHERE barcode=%s", [barcode])
            upquantity = cursor.fetchone()[0] - quantity
            cursor.execute("UPDATE products SET stock=%s WHERE barcode=%s", [upquantity, barcode])

    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM invoice;")
        rows = cursor.fetchall()
        for i in rows:
            barcode = i[0]
            itemname = i[1]
            quantity = i[4]
            amount = i[3]
            tax = i[2]
            cursor.execute("INSERT INTO purchase VALUES (%s,%s,%s,%s,%s)",[barcode,itemname,quantity,amount,tax])
        cursor.execute("TRUNCATE TABLE `invoice`;")

    return redirect("HomeView")

def ClearView(request):
    with connection.cursor() as cursor:
        cursor.execute("TRUNCATE TABLE invoice;")
    return redirect(HomeView)

def InventoryView(request):
    sum = 0

    if request.method == "POST" and request.POST.get('search') != "":
        search = request.POST.get('search')

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM products WHERE name LIKE %s",
                ['%' + search + '%'])
            rows = cursor.fetchall()
    else:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM products;")
            rows = cursor.fetchall()
    
    items = []
    for i in rows:
        item = {
            "barcode":i[0],
            "name":i[1],
            "stock":i[2],
            "costprice":i[3],
            "profit":i[4],
            "tax":i[5],
            "amount": round(float(i[3]) + int(i[4])/100*float(i[3]) + float(i[5])/100*float(i[3]),2),
            "total" : round((float(i[3]) + int(i[4])/100*float(i[3]) + float(i[5])/100*float(i[3])) * int(i[2]),2)
        }
        items.append(item)
    for i in items:
        sum += float(i["total"])
    sum = round(sum,2)
    text = num2words(sum, to='currency', lang='en_IN').title()
    text = text.replace("Euro", "Rupees")
    text = text.replace("Cents", "Paise")
    text = text.replace(",", "")
    text = text.replace("  ", " ")
    return render(request,"inventory.html",{"Items":items,"sum":sum,"words":text})

def RemoveView(request,id):

    with connection.cursor() as cursor:
        cursor.execute("DELETE FROM products WHERE barcode = %s",[id])
    return redirect(InventoryView)

def PurchaseView(request):
    sum,tax = 0,0
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM purchase;")
        rows = cursor.fetchall()
    items = []
    for i in rows:
        item = {
            "barcode":i[0],
            "name":i[1],
            "quantity":i[2],
            "amount":i[3],
            "tax":i[4],
            
        }
        items.append(item)
    for i in items:
        sum += float(i["amount"])
        tax += float(i['tax'])
    sum = round(sum,2)
    tax = round(tax,2)
    
    return render(request,"purchase.html",{"Items":items,"sum":sum,"tax":tax})
    