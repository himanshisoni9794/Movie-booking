from celery import shared_task
from django.core.mail import EmailMessage
from django.conf import settings
from .models import Booking
from .ticket import build_ticket


@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=True,
             retry_kwargs={"max_retries": 5})
def email_ticket(self, booking_id):

    booking = Booking.objects.select_related(
        "user", "show__movie", "show__screen__theater"
    ).get(pk=booking_id)

    if not booking.user.email:
        raise ValueError("User email address is missing.")

    pdf = build_ticket(booking)

    message = EmailMessage(
        subject=f"Your Movie Ticket - {booking.booking_id}",
        body=(
            f"Hello {booking.user.username},\n\n"
            "Your booking is confirmed. Your movie ticket is attached.\n\n"
            f"Booking ID: {booking.booking_id}\n"
            "Enjoy your movie!"
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[booking.user.email],
    )

    message.attach(
        f"{booking.booking_id}.pdf",
        pdf,
        "application/pdf"
    )

    message.send(fail_silently=False)

    return "Ticket email sent successfully."