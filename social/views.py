import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render
from .models import Post, Profile, Comment

@csrf_exempt
def social_home(request):
    return render(request, 'social_home.html')

# --- USER AUTHENTICATION HANDLERS ---
@csrf_exempt
def register_user(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        if User.objects.filter(username=data['username']).exists():
            return JsonResponse({'error': 'Username profile already exists!'}, status=400)
        user = User.objects.create_user(username=data['username'], password=data['password'])
        Profile.objects.create(user=user)
        return JsonResponse({'message': 'Social account registered successfully!'}, status=201)

@csrf_exempt
def login_user(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        user = authenticate(username=data['username'], password=data['password'])
        if user is not None:
            login(request, user)
            return JsonResponse({'message': 'Logged into feed successfully!', 'username': user.username})
        return JsonResponse({'error': 'Invalid profile credentials'}, status=400)

@csrf_exempt
def logout_user(request):
    logout(request)
    return JsonResponse({'message': 'Logged out of feed sessions successfully!'})

# --- MICROBLOG POSTS & FEED WORKFLOW ---
@csrf_exempt
def manage_posts(request):
    # GUESTS & REGISTERED USERS BOTH CAN VIEW ALL POSTS HERE
    if request.method == 'GET':
        posts = Post.objects.all().order_by('-created_at')
        posts_data = []
        for p in posts:
            # Gather nested comments data structures
            comments_list = [{
                'author': c.author.username,
                'text': c.text,
                'created_at': c.created_at.strftime('%m-%d %H:%M')
            } for c in p.comments.all().order_by('created_at')]

            posts_data.append({
                'id': p.id,
                'author': p.author.username,
                'content': p.content,
                'created_at': p.created_at.strftime('%Y-%m-%d %H:%M'),
                'likes_count': p.likes.count(),
                'shares_count': p.shares_count,
                'is_liked_by_me': request.user in p.likes.all() if request.user.is_authenticated else False,
                'comments': comments_list
            })
        return JsonResponse(posts_data, safe=False)

    # ONLY REGISTERED USERS CAN CREATE POSTS
    elif request.method == 'POST':
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Authentication required. Please log in first!'}, status=401)
        data = json.loads(request.body)
        if not data.get('content') or data.get('content').strip() == "":
            return JsonResponse({'error': 'Post status field cannot remain blank!'}, status=400)
        post = Post.objects.create(author=request.user, content=data['content'].strip())
        return JsonResponse({'message': 'Update published straight onto feed wall!'}, status=201)

# --- SOCIAL FEED LIKES ENGINE ---
@csrf_exempt
def like_post(request, post_id):
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Login required to like updates.'}, status=401)
        try:
            post = Post.objects.get(id=post_id)
            if request.user in post.likes.all():
                post.likes.remove(request.user)
                return JsonResponse({'message': 'Post unliked'})
            else:
                post.likes.add(request.user)
                return JsonResponse({'message': 'Post liked'})
        except Post.DoesNotExist:
            return JsonResponse({'error': 'Target post missing'}, status=404)

# --- NEW COMMENTS ENGINE ---
@csrf_exempt
def add_comment(request, post_id):
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Login required to post comments.'}, status=401)
        try:
            post = Post.objects.get(id=post_id)
            data = json.loads(request.body)
            if not data.get('text') or data.get('text').strip() == "":
                return JsonResponse({'error': 'Comment content cannot be empty!'}, status=400)
            Comment.objects.create(post=post, author=request.user, text=data['text'].strip())
            return JsonResponse({'message': 'Comment added successfully!'})
        except Post.DoesNotExist:
            return JsonResponse({'error': 'Target post missing'}, status=404)

# --- NEW SHARE ENGINE ---
@csrf_exempt
def share_post(request, post_id):
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Login required to share posts.'}, status=401)
        try:
            post = Post.objects.get(id=post_id)
            post.shares_count += 1
            post.save()
            return JsonResponse({'message': 'Post link copied to clipboard!', 'shares_count': post.shares_count})
        except Post.DoesNotExist:
            return JsonResponse({'error': 'Target post missing'}, status=404)