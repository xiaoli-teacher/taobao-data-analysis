from django.contrib.auth import logout
from django.shortcuts import redirect, render
from django.contrib import messages
from myapp.forms import RegistrationForm
from myapp.models import User

# 用户注册视图
def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']

            # 保存用户到数据库
            User.objects.create(username=username, email=email, password=password)
            messages.success(request, '注册成功！请登录。')
            return redirect('login')
    else:
        form = RegistrationForm()

    return render(request, 'register.html', {'form': form})

# 用户登录视图
def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        # 查询数据库
        try:
            user = User.objects.get(username=username, password=password)
            request.session['username'] = user.username  # 设置 session
            messages.success(request, f'欢迎回来，{username}！')
            return redirect('home')
        except User.DoesNotExist:
            messages.error(request, '用户名或密码不正确，请重试。')

    return render(request, 'login.html')

#退出
def logout_view(request):
    logout(request)
    return redirect('login')

