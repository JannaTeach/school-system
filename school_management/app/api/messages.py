"""נתיבי הודעות"""
from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from ..extensions import db
from ..models.message import Message, Notification
from ..models.user import User

messages_bp = Blueprint('messages', __name__, url_prefix='/messages')


@messages_bp.route('/')
@login_required
def inbox():
    """תיבת דואר נכנס"""
    messages = Message.query.filter_by(
        recipient_id=current_user.id
    ).order_by(Message.sent_at.desc()).all()

    return render_template('messages/inbox.html', messages=messages)


@messages_bp.route('/sent')
@login_required
def sent():
    """הודעות שנשלחו"""
    messages = Message.query.filter_by(
        sender_id=current_user.id
    ).order_by(Message.sent_at.desc()).all()

    return render_template('messages/sent.html', messages=messages)


@messages_bp.route('/new', methods=['GET', 'POST'])
@login_required
def compose():
    """כתיבת הודעה חדשה"""
    if request.method == 'POST':
        recipient_id = request.form.get('recipient_id')
        msg = Message(
            sender_id=current_user.id,
            recipient_id=int(recipient_id) if recipient_id else None,
            subject=request.form['subject'],
            body=request.form['body'],
            message_type='private',
            sent_at=datetime.utcnow()
        )
        db.session.add(msg)

        # Create notification for recipient
        if recipient_id:
            notif = Notification(
                user_id=int(recipient_id),
                title=f'הודעה חדשה מ{current_user.full_name}',
                body=request.form['subject'],
                type='message',
                link=f'/messages/{msg.id}' if msg.id else '/messages'
            )
            db.session.add(notif)

        try:
            db.session.commit()
            flash('ההודעה נשלחה בהצלחה', 'success')
            return redirect(url_for('messages.sent'))
        except Exception as e:
            db.session.rollback()
            flash(f'שגיאה: {str(e)}', 'error')

    users = User.query.filter(
        User.id != current_user.id,
        User.is_active == True,
        User.deleted_at.is_(None)
    ).order_by(User.last_name).all()

    return render_template('messages/compose.html', users=users)


@messages_bp.route('/<int:id>')
@login_required
def show(id):
    """קריאת הודעה"""
    msg = Message.query.get_or_404(id)
    if msg.recipient_id == current_user.id and not msg.is_read:
        msg.is_read = True
        db.session.commit()

    return render_template('messages/show.html', message=msg)
