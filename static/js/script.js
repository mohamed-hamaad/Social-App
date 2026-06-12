console.log("script.js loaded!");

// ============ PASSWORD TOGGLE ============
function togglePassword(id) {
    const input = document.getElementById(id);
    if (!input) return;
    input.type = input.type === "password" ? "text" : "password";
}

// ============ MOBILE MENU ============
document.addEventListener('DOMContentLoaded', () => {
    const menuToggle = document.getElementById('mobile-menu');
    const mobileMenu = document.getElementById('mobile-menu-items');
    if (menuToggle && mobileMenu) {
        menuToggle.addEventListener('click', () => {
            mobileMenu.classList.toggle('hidden');
        });
    }
});

// ============ CSRF ============
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        document.cookie.split(';').forEach(cookie => {
            cookie = cookie.trim();
            if (cookie.startsWith(name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
            }
        });
    }
    return cookieValue;
}

// ============ LIKE ============
function toggleLike(button, postId) {
    fetch(`/like_post/${postId}/`, {
        method: 'POST',
        headers: { 'X-CSRFToken': getCookie('csrftoken') }
    })
    .then(res => res.json())
    .then(data => {
        button.querySelector('.like-count').textContent = data.likes_count;
        if (data.liked) {
            button.classList.add('text-orange-400');
            button.classList.remove('text-gray-500');
        } else {
            button.classList.remove('text-orange-400');
            button.classList.add('text-gray-500');
        }
    });
}

// ============ COMMENT SIDEBAR ============
let currentPostId = null;

function openCommentSidebar(postId) {
    currentPostId = postId;
    document.getElementById('comment-overlay').style.display = 'block';
    document.getElementById('comment-sidebar').style.display = 'flex';
    document.getElementById('comment-input').value = '';
    loadComments(postId);
}

function closeCommentSidebar() {
    document.getElementById('comment-overlay').style.display = 'none';
    document.getElementById('comment-sidebar').style.display = 'none';
    currentPostId = null;
}

function loadComments(postId) {
    fetch(`/get_comments/${postId}/`)
    .then(res => res.json())
    .then(data => {
        const list = document.getElementById('comments-list');
        list.innerHTML = '';
        if (data.comments.length === 0) {
            list.innerHTML = '<p class="text-gray-600 text-sm text-center">No comments yet.</p>';
            return;
        }
        data.comments.forEach(comment => {
            list.appendChild(buildComment(comment));
        });
    });
}

function buildComment(comment) {
    const div = document.createElement('div');
    div.classList.add('flex', 'flex-col', 'gap-1');
    div.innerHTML = `
        <div class="flex items-start gap-2">
            <img src="${comment.profile_image}" alt="${comment.username}" class="w-8 h-8 rounded-full">
            <a href="${comment.profile_url}" class="text-xs font-semibold text-orange-400 hover:text-orange-300 whitespace-nowrap">${comment.username}</a>
            <p class="text-sm text-gray-300 leading-relaxed">${comment.content}</p>
        </div>
        <div class="flex items-center gap-3 ml-1">
            <span class="text-[11px] text-gray-600">${comment.created_at}</span>
            <button onclick="showReplyInput(${comment.id})" class="text-[11px] text-gray-500 hover:text-orange-400 transition-colors bg-transparent border-none cursor-pointer">Reply</button>
            ${comment.can_delete
                ? `<a href="/delete_comment/${comment.id}/" class="text-[11px] text-red-400 hover:text-red-300">Delete</a>`
                : ''
            }
        </div>
        <div id="reply-input-${comment.id}" class="hidden ml-4 mt-1 gap-2">
            <input type="text" id="reply-text-${comment.id}" placeholder="Write a reply..."
                class="flex-1 bg-gray-800 text-white text-xs rounded-lg px-3 py-1.5 focus:outline-none focus:ring-1 focus:ring-orange-500">
            <button onclick="submitReply(${comment.id})"
                class="bg-orange-600 hover:bg-orange-500 text-white text-xs px-3 py-1.5 rounded-lg transition-colors">
                Reply
            </button>
        </div>
        <div id="replies-${comment.id}" class="ml-4 flex flex-col gap-2 mt-1">
            ${comment.replies.map(reply => `
                <div class="flex items-start gap-2">
                    <img src="${reply.profile_image}" alt="${reply.username}" class="w-6 h-6 rounded-full">
                    <a href="${reply.profile_url}" class="text-xs font-semibold text-orange-400 hover:text-orange-300 whitespace-nowrap">${reply.username}</a>
                    <p class="text-xs text-gray-400 leading-relaxed">${reply.content}</p>
                </div>
                <span class="text-[11px] text-gray-600 ml-1">${reply.created_at}</span>
            `).join('')}
        </div>
    `;
    return div;
}

function showReplyInput(commentId) {
    const input = document.getElementById(`reply-input-${commentId}`);
    input.classList.toggle('hidden');
    if (!input.classList.contains('hidden')) {
        document.getElementById(`reply-text-${commentId}`).focus();
    }
}

function submitComment() {
    const input = document.getElementById('comment-input');
    const content = input.value.trim();
    if (!content) return;

    fetch(`/comment_post/${currentPostId}/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCookie('csrftoken'),
            'Content-Type': 'application/x-www-form-urlencoded'
        },
        body: `content=${encodeURIComponent(content)}`
    })
    .then(res => res.json())
    .then(data => {
        input.value = '';
        loadComments(currentPostId);
        const countEl = document.getElementById(`comment-count-${currentPostId}`);
        if (countEl) countEl.textContent = parseInt(countEl.textContent) + 1;
    });
}

function submitReply(commentId) {
    const input = document.getElementById(`reply-text-${commentId}`);
    const content = input.value.trim();
    if (!content) return;

    fetch(`/reply_comment/${commentId}/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCookie('csrftoken'),
            'Content-Type': 'application/x-www-form-urlencoded'
        },
        body: `content=${encodeURIComponent(content)}`
    })
    .then(res => res.json())
    .then(data => {
        input.value = '';
        const repliesDiv = document.getElementById(`replies-${commentId}`);
        const newReply = document.createElement('div');
        newReply.classList.add('flex', 'flex-col', 'gap-0.5');
        newReply.innerHTML = `
            <div class="flex items-start gap-2">
                <img src="${data.profile_image}" alt="${data.username}" class="w-6 h-6 rounded-full">
                <a href="${data.profile_url}" class="text-xs font-semibold text-orange-400 hover:text-orange-300 whitespace-nowrap">${data.username}</a>
                <p class="text-xs text-gray-400 leading-relaxed">${data.content}</p>
            </div>
            <span class="text-[11px] text-gray-600 ml-1">${data.created_at}</span>
        `;
        repliesDiv.appendChild(newReply);
        document.getElementById(`reply-input-${commentId}`).classList.add('hidden');
    });
}

document.querySelector('input[type="file"]').addEventListener('change', function() {
    const preview = document.getElementById('image-preview');
    preview.src = URL.createObjectURL(this.files[0]);
    preview.classList.remove('hidden');
});