from django.shortcuts import get_object_or_404, render, redirect
from .models import Post, Comment, Notification, Profile
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib.auth import logout, login, authenticate
from django.contrib.auth.models import User
from .forms import CommentForm, CompleteProfileForm, PostForm, RegistrationForm, LoginForm, ProfileForm
from django.contrib import messages
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.http import JsonResponse
# Create your views here.
def home(request):
    posts = Post.objects.all().order_by('-created_at')
    comment_form = CommentForm() 
    for post in posts:
        post.edit_form = PostForm(instance=post)
        post.is_liked = post.likes.filter(id=request.user.id).exists
    post.comments_count = post.comments.filter(parent=None).count()
    return render(request, 'home.html', {
        'posts': posts,
        'comment_form': comment_form
    })
    
@login_required
def create_post(request):
    if request.method == "POST":
        title = request.POST.get("title")
        content = request.POST.get("content")
        form = PostForm(request.POST, request.FILES)
        if title and content:
            Post.objects.create(
                user=request.user,
                title=title,
                content=content,
                image=request.FILES.get('image')
            )
            return redirect("home")

    return render(request, "home.html")

def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.create(user=user)  # يعمل Profile فاضي
            return redirect('complete_profile', username=user.username)
    else:
        form = RegistrationForm()
    return render(request, 'register.html', {'form': form})

def complete_profile(request, username):
    user = get_object_or_404(User, username=username)
    profile = user.profile

    if request.method == 'POST':
        form = CompleteProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            login(request, user)    
            return redirect('home')
    else:
        form = CompleteProfileForm(instance=profile)

    return render(request, 'complete_profile.html', {'form': form})

def login_view(request):
    form = LoginForm(request, data=request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
        

    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('home')

@login_required
def profile(request, username):
    user = get_object_or_404(User, username=username)
    profile, created = Profile.objects.get_or_create(user=user)
    posts = Post.objects.filter(user=user).order_by('-created_at')

    for post in posts:
        post.edit_form = PostForm(instance=post)

    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile', username=user.username)
    else:
        form = ProfileForm(instance=profile)

    return render(request, 'profile.html', {
        'profile': profile,
        'form': form,
        'posts': posts
    })

@login_required
def like_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if request.user in post.likes.all():
        post.likes.remove(request.user)
        liked = False
    else:
        post.likes.add(request.user)
        liked = True
        if post.user != request.user:
            Notification.objects.create(
                sender=request.user,
                receiver=post.user,
                notification_type='like',
                post=post
            )
    return redirect('home')

@login_required
def comment_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.user = request.user
            comment.save()
            if request.user:
                Notification.objects.create(
                    sender=request.user,
                    receiver=post.user,
                    notification_type='comment',
                    post=post,
                    comment=comment
                )
        return redirect('home')
    else:
        form = CommentForm()
    return render(request, 'comment_form.html', {'form': form, 'post': post})


@login_required
def notifications(request):
    notifications = Notification.objects.filter(receiver=request.user).order_by('-created_at')
    notifications.update(is_read=True)  # mark all as read on open
    return render(request, 'notifications.html', {'notifications': notifications})

@login_required
def edit_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, user=request.user)

    if request.method == 'POST':
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            return redirect('profile', username=request.user.username)  # 👈 يرجع للبروفايل
    else:
        form = PostForm(instance=post)

    return render(request, 'profile.html', {'form': form, 'post': post})


@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, user=request.user)
    post.delete()
    return redirect('profile', username=request.user.username)

@login_required
@require_POST
def reply_comment(request, comment_id):
    parent_comment = get_object_or_404(Comment, id=comment_id)
    content = request.POST.get('content', '').strip()

    if not content:
        return JsonResponse({'error': 'Empty reply'}, status=400)

    reply = Comment.objects.create(
        user=request.user,
        post=parent_comment.post,
        content=content,
        parent=parent_comment
    )

    if parent_comment.user != request.user:
        Notification.objects.create(
            sender=request.user,
            receiver=parent_comment.user,
            notification_type='comment',
            post=parent_comment.post
        )

    return JsonResponse({
        'id': reply.id,
        'username': reply.user.username,
        'content': reply.content,
        'created_at': reply.created_at.strftime('%Y-%m-%d %H:%M'),
        'profile_url': f'/profile/{reply.user.username}/'
    })


def get_comments(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    comments = post.comments.filter(parent=None).order_by('created_at')
    
    data = []
    for comment in comments:
        data.append({
            'id': comment.id,
            'username': comment.user.username,
            'content': comment.content,
            'created_at': comment.created_at.strftime('%b %d, %Y'),
            'profile_url': f'/profile/{comment.user.username}/',
            'profile_image': comment.user.profile.profile_picture.url if comment.user.profile.profile_picture else None,
            'can_delete': request.user == comment.post.user or request.user == comment.user,
            'replies': [
                {
                    'id': reply.id,
                    'username': reply.user.username,
                    'content': reply.content,
                    'created_at': reply.created_at.strftime('%b %d, %Y'),
                    'profile_url': f'/profile/{reply.user.username}/',
                    'profile_image': reply.user.profile.profile_picture.url if reply.user.profile.profile_picture else None,
                }
                for reply in comment.replies.all()
            ]
        })

    return JsonResponse({'comments': data})

@login_required
def delete_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    
    if request.user == comment.post.user or request.user == comment.user:
        comment.delete()

    return redirect('home')