#from django.shortcuts import render

# Create your views here.
from django.db.models import Sum, F, Count
from django.db.models.functions import TruncDate
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy

from .models import Customer, Product, Order, OrderItem
from .forms import CustomerForm, ProductForm, OrderForm


# -----------------------
# WEB CRUD (Customers)
# -----------------------
class CustomerListView(ListView):
    model = Customer
    template_name = "customers/list.html"
    context_object_name = "customers"


class CustomerCreateView(CreateView):
    model = Customer
    form_class = CustomerForm
    template_name = "customers/form.html"
    success_url = reverse_lazy("customers_list")


class CustomerUpdateView(UpdateView):
    model = Customer
    form_class = CustomerForm
    template_name = "customers/form.html"
    success_url = reverse_lazy("customers_list")


class CustomerDeleteView(DeleteView):
    model = Customer
    template_name = "confirm_delete.html"
    success_url = reverse_lazy("customers_list")


# -----------------------
# WEB CRUD (Products)
# -----------------------
class ProductListView(ListView):
    model = Product
    template_name = "products/list.html"
    context_object_name = "products"


class ProductCreateView(CreateView):
    model = Product
    form_class = ProductForm
    template_name = "products/form.html"
    success_url = reverse_lazy("products_list")


class ProductUpdateView(UpdateView):
    model = Product
    form_class = ProductForm
    template_name = "products/form.html"
    success_url = reverse_lazy("products_list")


class ProductDeleteView(DeleteView):
    model = Product
    template_name = "confirm_delete.html"
    success_url = reverse_lazy("products_list")


# -----------------------
# WEB CRUD (Orders)
# -----------------------
class OrderListView(ListView):
    model = Order
    template_name = "orders/list.html"
    context_object_name = "orders"


class OrderCreateView(CreateView):
    model = Order
    form_class = OrderForm
    template_name = "orders/form.html"
    success_url = reverse_lazy("orders_list")


class OrderUpdateView(UpdateView):
    model = Order
    form_class = OrderForm
    template_name = "orders/form.html"
    success_url = reverse_lazy("orders_list")


class OrderDeleteView(DeleteView):
    model = Order
    template_name = "confirm_delete.html"
    success_url = reverse_lazy("orders_list")


def order_detail(request, pk: int):
    order = get_object_or_404(Order, pk=pk)
    items = order.items.select_related("product").all()
    return render(request, "orders/detail.html", {"order": order, "items": items})


# -----------------------
# AJAX: live product search
# -----------------------
def ajax_product_search(request):
    q = (request.GET.get("q") or "").strip()
    products = Product.objects.filter(name__icontains=q).values("id", "name", "price", "stock_qty")[:10]
    return JsonResponse({"results": list(products)})


# -----------------------
# AJAX: add order item without reload
# -----------------------
def ajax_add_order_item(request, order_id: int):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    order = get_object_or_404(Order, pk=order_id)
    product_id = request.POST.get("product_id")
    qty = int(request.POST.get("quantity", "1"))

    product = get_object_or_404(Product, pk=product_id)

    # simple stock check
    if qty <= 0:
        return JsonResponse({"error": "Quantity must be >= 1"}, status=400)
    if product.stock_qty < qty:
        return JsonResponse({"error": "Not enough stock"}, status=400)

    item = OrderItem.objects.create(
        order=order,
        product=product,
        quantity=qty,
        unit_price=product.price,
    )
    # update stock
    product.stock_qty = product.stock_qty - qty
    product.save(update_fields=["stock_qty"])

    return JsonResponse({
        "message": "Added",
        "item": {
            "id": item.id,
            "product": product.name,
            "quantity": item.quantity,
            "unit_price": str(item.unit_price),
            "line_total": str(item.line_total),
        },
        "order_total": str(order.total_amount),
    })


# -----------------------
# Dashboard page
# -----------------------
def dashboard(request):
    return render(request, "dashboard.html")


# -----------------------
# Chart.js data endpoints (4 charts)
# -----------------------
def chart_sales_trend(request):
    # line chart: total revenue per day
    qs = (
        OrderItem.objects
        .select_related("order")
        .annotate(day=TruncDate("order__created_at"))
        .values("day")
        .annotate(revenue=Sum(F("quantity") * F("unit_price")))
        .order_by("day")
    )
    labels = [str(x["day"]) for x in qs]
    data = [float(x["revenue"] or 0) for x in qs]
    return JsonResponse({"labels": labels, "data": data})


def chart_top_products(request):
    # bar chart: top 5 products by quantity sold
    qs = (
        OrderItem.objects
        .values("product__name")
        .annotate(qty=Sum("quantity"))
        .order_by("-qty")[:5]
    )
    labels = [x["product__name"] for x in qs]
    data = [int(x["qty"] or 0) for x in qs]
    return JsonResponse({"labels": labels, "data": data})


def chart_orders_by_status(request):
    # pie chart: count by status
    qs = Order.objects.values("status").annotate(cnt=Count("id")).order_by("status")
    labels = [x["status"] for x in qs]
    data = [int(x["cnt"] or 0) for x in qs]
    return JsonResponse({"labels": labels, "data": data})


def chart_revenue_by_category(request):
    # doughnut or bar: revenue by product category
    qs = (
        OrderItem.objects
        .values("product__category")
        .annotate(revenue=Sum(F("quantity") * F("unit_price")))
        .order_by("product__category")
    )
    labels = [x["product__category"] for x in qs]
    data = [float(x["revenue"] or 0) for x in qs]
    return JsonResponse({"labels": labels, "data": data})
