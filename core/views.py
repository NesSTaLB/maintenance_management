from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.conf import settings
from functools import wraps
from django.views.decorators.http import require_POST
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.utils import timezone
from django.views import View
from django.db.models import Q
from .models import MaintenanceRequest, Technician, Client, Project, Product, NewPriceOffer
from .forms import (
    MaintenanceRequestForm, 
    TechnicianForm, 
    ClientForm, 
    CustomUserCreationForm, 
    ProjectForm, 
    ProductForm, 
    PriceOfferForm
)

def staff_required(view):
    @login_required
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapped

# عرض الصفحة الرئيسية
def home(request):
    context = {}
    if request.user.is_authenticated:
        qs = MaintenanceRequest.objects.all()
        if not request.user.is_staff:
            qs = qs.filter(assigned_to__user=request.user)
        context = {'total': qs.count(), 'pending': qs.filter(status='Pending').count(),
                   'progress': qs.filter(status='In Progress').count(), 'completed': qs.filter(status='Completed').count()}
        if request.user.is_staff:
            context.update(clients_count=Client.objects.count(), projects_count=Project.objects.count(), products_count=Product.objects.count())
    return render(request, 'core/index.html', context)

# عرض تسجيل المستخدمين
def register(request):
    if not settings.ALLOW_PUBLIC_REGISTRATION:
        raise PermissionDenied
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=password)
            login(request, user)
            return redirect('maintenance_requests')
    else:
        form = CustomUserCreationForm()
    return render(request, 'core/register.html', {'form': form})

# عرض طلبات الصيانة
@login_required
def maintenance_requests(request):
    requests = MaintenanceRequest.objects.select_related('air_conditioner', 'assigned_to__user')
    if not request.user.is_staff:
        requests = requests.filter(assigned_to__user=request.user)
    status = request.GET.get('status', '')
    if status in ('Pending', 'In Progress', 'Completed'):
        requests = requests.filter(status=status)
    requests = requests.order_by('-request_date', '-pk')
    return render(request, 'core/maintenance_requests.html', {'requests': requests, 'current_date': timezone.localdate(), 'selected_status': status})

# إنشاء طلب صيانة جديد باستخدام View
class MaintenanceRequestCreateView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.is_staff

    def get(self, request):
        form = MaintenanceRequestForm()
        return render(request, 'core/create_maintenance_request.html', {'form': form})

    def post(self, request):
        form = MaintenanceRequestForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('maintenance_requests')
        return render(request, 'core/create_maintenance_request.html', {'form': form})

# عرض قائمة الفنيين
@staff_required
def technicians_list(request):
    technicians = Technician.objects.select_related('user')
    return render(request, 'core/technicians_list.html', {'technicians': technicians})

# عرض تسجيل فني جديد
@staff_required
def register_technician(request):
    if request.method == 'POST':
        user_form = TechnicianForm(request.POST)
        if user_form.is_valid():
            user_form.save()
            return redirect('technicians_list')
    else:
        user_form = TechnicianForm()
    return render(request, 'core/register_technician.html', {'form': user_form})

# عرض قائمة العملاء مع ميزة البحث
@staff_required
def client_list(request):
    query = request.GET.get('search', '')
    clients = Client.objects.filter(Q(name__icontains=query) | Q(phone_number__icontains=query)) if query else Client.objects.all()
    return render(request, 'core/client_list.html', {'clients': clients, 'search': query})

# إنشاء عميل جديد مع إرسال إشعار بريد إلكتروني
@staff_required
def create_client(request):
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('client_list')
    else:
        form = ClientForm()
    return render(request, 'core/create_client.html', {'form': form})

# تعديل عميل
@staff_required
def edit_client(request, client_id):
    client = get_object_or_404(Client, id=client_id)
    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
            return redirect('client_list')
    else:
        form = ClientForm(instance=client)
    return render(request, 'core/edit_client.html', {'form': form, 'client': client})

# حذف عميل
@staff_required
def delete_client(request, client_id):
    client = get_object_or_404(Client, id=client_id)
    if request.method == 'POST':
        client.delete()
        return redirect('client_list')
    return render(request, 'core/delete_client.html', {'client': client})

# عرض قائمة المشاريع
@staff_required
def project_list(request):
    projects = Project.objects.select_related('client')
    return render(request, 'core/projects/project_list.html', {'projects': projects})

# إنشاء مشروع جديد
@staff_required
def create_project(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('project_list')
    else:
        form = ProjectForm()
    return render(request, 'core/projects/create_project.html', {'form': form})

# عرض قائمة المنتجات
@staff_required
def product_list(request):
    products = Product.objects.all()
    return render(request, 'core/product_list.html', {'products': products})

# تفاصيل المنتج
@staff_required
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'core/product_detail.html', {'product': product})

# إضافة منتج جديد
@staff_required
def create_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('product_list')
    else:
        form = ProductForm()
    return render(request, 'core/create_product.html', {'form': form})

# تعديل منتج
@staff_required
def update_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            return redirect('product_list')
    else:
        form = ProductForm(instance=product)
    return render(request, 'core/update_product.html', {'form': form, 'product': product})

# حذف منتج
@staff_required
def delete_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        product.delete()
        return redirect('product_list')
    return render(request, 'core/delete_product.html', {'product': product})

# عرض قائمة عروض الأسعار
@staff_required
def price_offer_list(request):
    offers = NewPriceOffer.objects.select_related('product', 'client')
    return render(request, 'core/price_offer_list.html', {'offers': offers})

# تفاصيل عرض السعر
@staff_required
def price_offer_detail(request, price_offer_id):
    offer = get_object_or_404(NewPriceOffer, id=price_offer_id)
    return render(request, 'core/price_offer_detail.html', {'offer': offer})

# إضافة عرض سعر جديد
@staff_required
def create_price_offer(request):
    if request.method == 'POST':
        form = PriceOfferForm(request.POST)
        if form.is_valid():
            offer = form.save(commit=False)
            offer.save()
            return redirect('price_offer_list')
    else:
        form = PriceOfferForm()
    return render(request, 'core/create_price_offer.html', {'form': form})

# تعديل عرض السعر
@staff_required
def update_price_offer(request, price_offer_id):
    offer = get_object_or_404(NewPriceOffer, id=price_offer_id)
    if request.method == 'POST':
        form = PriceOfferForm(request.POST, instance=offer)
        if form.is_valid():
            form.save()
            return redirect('price_offer_list')
    else:
        form = PriceOfferForm(instance=offer)
    return render(request, 'core/update_price_offer.html', {'form': form, 'offer': offer})

# حذف عرض السعر
@staff_required
def delete_price_offer(request, price_offer_id):
    offer = get_object_or_404(NewPriceOffer, id=price_offer_id)
    if request.method == 'POST':
        offer.delete()
        return redirect('price_offer_list')
    return render(request, 'core/delete_price_offer.html', {'offer': offer})

@login_required
@require_POST
def update_maintenance_status(request, request_id):
    qs = MaintenanceRequest.objects.all()
    if not request.user.is_staff:
        qs = qs.filter(assigned_to__user=request.user)
    item = get_object_or_404(qs, pk=request_id)
    status = request.POST.get('status')
    if status not in ('Pending', 'In Progress', 'Completed'):
        from django.http import HttpResponseBadRequest
        return HttpResponseBadRequest('Invalid status')
    item.status = status
    item.save(update_fields=['status'])
    return redirect('maintenance_requests')
