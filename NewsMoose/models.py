# NewsMoose/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

'''
Models for the News application is created here.
'''


class CustomUser(AbstractUser):
    """
    This custom user model extends Django's :class:`AbstractUser`.

    Provides authentication functionality and additional fields to manage
    reader subscriptions.

    Inherited fields from :class:`AbstarctUser` include ``username``,
    ``email`` and ``password``.

    :ivar publisher_subscriptions: Represents reader subscriptions to a
        publisher.
    :type publisher_subscriptions: ManyToManyField
    :ivar journalist_subscriptions: Represents reader subscriptions to a
        journalist.
    :type journalist_subscriptions: ManyToManyField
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
        '''
        Returns the username as a string representation.

        :return: User's username.
        :rtype: str
        '''
        return self.username


class Article(models.Model):
    '''
    Model for storing articles.

    :ivar title: Title of article.
    :type title: CharField

    :ivar content: Main content of the article.
    :type content: TextField

    :ivar author: Journalist who wrote the artice.
    :type author: ForeignKey associated with :class:`CustomUser`

    :ivar created_at: Date and time when article was created.
    :type created_at: DateTimeField

    :ivar approved: Indication if article is approved or not.
    :type approved: BooleanFeald

    :ivar status: Current workflow status of an article.
    :type status: CharField

    :ivar publisher: Publisher associated with the article. a ``None``
        value inducates an independent article.
    :type publisher: ForeignKey associated with :class:`Publisher` or None.

    :ivar editor: Editor assigned to review article.
    :type editor: ForeignKey associated with :class:`CustomUser` or None
    '''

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
        '''
        Returns the article title as string representation.

        :return: The article title.
        :rtype: str
        '''
        return self.title

    class Meta:
        '''
        Configuration of model permissions.

        Django's default model permissions are disabled. Below are custom
        permissions defined for the application.

        :permission add_article: Allows users to add articles.
        :permission update_article: Allows users to update articles.
        :permission delete_article: Allows users to delete articles.
        :permission view_article: Allows users to view articles.
        :permission approve_article: Allows editors to approve articles.
        '''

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
