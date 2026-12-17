# NewsMoose/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

'''
Models for the News application is created here.
'''


class CustomUser(AbstractUser):
    """
    This is a custom user model extending Django
    :class: `~django.contrib.auth.models.AbstractUser` to include
    role-based subscriptions.
    
    Inherits standard fields (``username``, ``email``, ``password``)
    from ``AbstractUser``.

    :param publisher_subscriptions: Publishers that the reader is
        subscribed to.
    :type publisher_subscriptions: django.db.models.ManyToManyField
    :param journalist_subscriptions: Journalist that the reader is
        subscribed to.
    :type journalist_subscriptions: django.db.models.ManyToManyField
    """
    # Reader only fields (see NewsMoose/views.py resigterUser)
    publisher_subscriptions = models.ManyToManyField(
        'Publisher',
        blank=True,
        related_name="publisher_subscribers"
    )
    journalist_subscriptions = models.ManyToManyField(
        'self',
        symmetrical=False,
        blank=True,
        related_name="journalist_subscribers"
    )

    def __str__(self):
        return self.username


class Article(models.Model):
    """
    Model for storing articles.

    :param title: Article title.
    :type title: django.db.models.CharField
    :param content: Content of the article.
    :type content: django.db.models.TextField
    :param author: The author that created the article.
    :type author: django.db.models.ForeignKey
    :param created_at: Date and time the article was created.
    :type created_at: django.db.models.DateTimeField
    :param approved: Boolean indicating if an article is approved or not.
    :type approved: django.db.models.BooleanField
    :param status: Status of the article (e.g. 'DRAFT').
    :type status: django.db.models.CharField
    :param publisher: The publisher if the article is published for a
        specific publisher.
    :type publisher: django.db.models.ForeignKey
    :param editor: The editor assigned to review the article for approval.
    :type editor: django.db.models.ForeignKey
    """

    title = models.CharField(max_length=255)
    content = models.TextField()
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="articles"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    approved = models.BooleanField(default=False)
    status = models.CharField(
        max_length=20,
        default="DRAFT"
    )
    publisher = models.ForeignKey(
        'Publisher',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="publisher_articles"
    )
    editor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="review_articles"
    )

    def __str__(self):
        return self.title

    class Meta:
        """
        This is metadata for :class:`Article`.

        It disables Django standard permissions and adds model specific
        permissions for users interacting with the Article model.
        """
        default_permissions = ()
        permissions = [
            ("add_article", "Can add articles"),
            ("update_article", "Can update articles"),
            ("delete_article", "Can delete articles"),
            ("view_article", "Can view articles"),
            ("approve_article", "Can approve articles"),
        ]


class Publisher(models.Model):
    '''
    Model for storing publishers.

    Fields:
    - name: Publisher name.
    - description: Description of publisher.
    - editors: ManyToManyField for editors belonging to publisher.
    - journalists: ManyToManyField for journalists belonging to publisher.
    - approved: BooleanField for approval by admin to create publisher.

    Methods:
    - __str__: Returns a string representation of publisher name.

    Subclass:
    - Meta: Permissions for users to interact with the publisher model.
    '''

    name = models.CharField(max_length=255)
    description = models.TextField()
    editors = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name="editors"
    )
    journalists = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name="journalists"
    )
    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="managers"
    )

    def __str__(self):
        return self.name

    class Meta:
        default_permissions = ()
        permissions = [
            ("view_publisher", "Can view publisher"),
            ("add_publisher", "Can create publisher"),
            ("delete_publisher", "Can delete publisher"),
            ("update_publisher", "Can update publisher"),
        ]


class Newsletter(models.Model):
    '''
    Model for storing newsletters.

    Fields:
    - title: Title of the newsletter.
    - description: Description of the newsletter.
    - created_at: Date and time the newsletter was created.
    - author: The author of the newsletter.
    - articles: ManyToManyField to Article model for articles in newsletter.

    Methods:
    - __str__: Returns a string representation of the newsletter title.

    Subclass:
    - Meta: Permissions for users interacting with the Newsletter model.
    '''

    title = models.CharField(max_length=255)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="newsletter_author"
    )
    status = models.CharField(
        max_length=20,
        default="DRAFT"
    )
    approved = models.BooleanField(default=False)
    articles = models.ManyToManyField(
        Article,
        blank=True,
        related_name="newsletter_articles"
    )
    publisher = models.ForeignKey(
        'Publisher',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="publisher_newsletters"
    )
    editor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="review_newsletters"
    )

    def __str__(self):
        return self.title

    class Meta:
        default_permissions = ()
        permissions = [
            ("add_newsletter", "Can add newsletter"),
            ("update_newsletter", "Can edit newsletter"),
            ("delete_newsletter", "Can delete newsletter"),
            ("view_newsletter", "Can view newsletter"),
            ("approve_newsletter", "Can approve newsletter"),
        ]


class ResetToken(models.Model):
    '''
    Model for storing tokens for use in resetting passwords.

    Fields:
    - user: User from the CustomUser model.
    - token: Token generated from utils.gen_reset_url(user).
    - expiry_date: Date and time when token expires.
    - used: Boolean field to determine is a token was used or not.

    - __str__: Returns a string representation of the model.
    '''

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE)
    token = models.CharField(max_length=500)
    expiry_date = models.DateTimeField()
    used = models.BooleanField(default=False)

    def __str__(self):
        return f"ResetToken(user={self.user.username}, token={self.token[:10]}..., used={self.used})"
