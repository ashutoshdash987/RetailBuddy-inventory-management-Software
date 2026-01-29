"""
URL configuration for RetailBuddy project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from RetailBuddy.views import *

urlpatterns = [
    path('admin/', admin.site.urls),
    path('',HomeView,name='HomeView'),
    path('additems',AddView,name='AddView'),
    path('updateitems',UpdateView,name='UpdateView'),
    path('Delete/<int:id>',DeleteView,name='DeleteView'),
    path('print',PrintView,name="PrintView"),
    path('save',SaveView,name="SaveView"),
    path('clear',ClearView,name="ClearView"),
    path('inventory',InventoryView,name="InventoryView"),
    path('remove/<int:id>',RemoveView,name="RemoveView"),
    path('purchase',PurchaseView,name="PurchaseView"),
]
