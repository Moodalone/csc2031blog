from flask import Blueprint, render_template, flash, url_for, redirect
from config import db, Post
from posts.forms import PostForm
from sqlalchemy import desc
from flask_login import current_user, login_required
from config import role_required


posts_bp = Blueprint('posts', __name__, template_folder='templates')


@posts_bp.route('/posts')
@login_required
@role_required('end_user')
def posts():
    # Fetch posts created by the logged-in user
    user_posts = Post.query.filter_by(userid=current_user.id).order_by(desc('id')).all()
    return render_template('posts/posts.html', posts=user_posts)


@posts_bp.route('/create', methods=['GET', 'POST'])
@login_required
@role_required('end_user')
def create():
    form = PostForm()
    if form.validate_on_submit():
        # Create a new post with the logged-in user's ID
        new_post = Post(title=form.title.data, body=form.body.data, userid=current_user.id)
        db.session.add(new_post)
        db.session.commit()
        flash('Post created successfully.', category='success')
        return redirect(url_for('posts.posts'))
    return render_template('posts/create.html', form=form)


@posts_bp.route('/<int:id>/update', methods=['GET', 'POST'])
@login_required
@role_required('end_user')
def update(id):
    # Query the post by ID
    post_to_update = Post.query.filter_by(id=id).first()

    # Ensure the logged-in user owns the post
    if not post_to_update or post_to_update.userid != current_user.id:
        flash('You are not authorized to update this post.', 'danger')
        return redirect(url_for('posts.posts'))

    # Create the form
    form = PostForm()
    if form.validate_on_submit():
        # Update the post using the model's `update` method
        post_to_update.update(title=form.title.data, body=form.body.data)
        flash('Post updated successfully.', 'success')
        return redirect(url_for('posts.posts'))

    # Prepopulate the form with the current post data
    form.title.data = post_to_update.title
    form.body.data = post_to_update.body
    return render_template('posts/update.html', form=form)



@posts_bp.route('/<int:id>/delete')
@login_required
@role_required('end_user')
def delete(id):
    post_to_delete = Post.query.filter_by(id=id).first()

    # Ensure only the post owner can delete
    if not post_to_delete or post_to_delete.userid != current_user.id:
        flash('You are not authorized to delete this post.', 'danger')
        return redirect(url_for('posts.posts'))

    db.session.delete(post_to_delete)
    db.session.commit()
    flash('Post deleted successfully.', 'success')
    return redirect(url_for('posts.posts'))
