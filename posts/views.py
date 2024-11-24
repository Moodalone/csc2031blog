from flask import Blueprint, render_template, flash, url_for, redirect
from config import db, Post
from posts.forms import PostForm
from sqlalchemy import desc
from flask_login import current_user, login_required


posts_bp = Blueprint('posts', __name__, template_folder='templates')



@posts_bp.route('/posts')
@login_required  # Ensure only logged-in users can view this page
def posts():
    # Fetch posts created by the logged-in user
    user_posts = Post.query.filter_by(userid=current_user.id).order_by(desc('id')).all()

    return render_template('posts/posts.html', posts=user_posts)


@posts_bp.route('/create', methods=('GET', 'POST'))
@login_required
def create():
    form = PostForm()

    if form.validate_on_submit():
        # Create a new post with the logged-in user's ID
        new_post = Post(title=form.title.data, body=form.body.data, userid=current_user.id)

        db.session.add(new_post)
        db.session.commit()

        flash('Post created', category='success')
        return redirect(url_for('posts.posts'))

    return render_template('posts/create.html', form=form)


@posts_bp.route('/<int:id>/update', methods=('GET', 'POST'))
@login_required
def update(id):

    post_to_update = Post.query.filter_by(id=id).first()

    if not post_to_update:
        return redirect(url_for('posts.posts'))

    form = PostForm()

    if form.validate_on_submit():
        post_to_update.update(title=form.title.data, body=form.body.data)

        flash('Post updated', category='success')
        return redirect(url_for('posts.posts'))

    form.title.data = post_to_update.title
    form.body.data = post_to_update.body

    return render_template('posts/update.html', form=form)

@posts_bp.route('/<int:id>/delete')
@login_required
def delete(id):
    Post.query.filter_by(id=id).delete()
    db.session.commit()

    flash('Post deleted', category='success')
    return redirect(url_for('posts.posts'))