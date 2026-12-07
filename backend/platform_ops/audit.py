from .models import AuditEvent


def client_ip(request):
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def record_audit(request, action, summary, entity=None, metadata=None):
    """Append an audit event. Never raises into the caller's workflow."""
    actor = getattr(request, "user", None)
    if actor is not None and not getattr(actor, "is_authenticated", False):
        actor = None
    entity_type = ""
    entity_id = ""
    if entity is not None:
        entity_type = entity.__class__.__name__
        entity_id = str(getattr(entity, "pk", ""))
    return AuditEvent.objects.create(
        actor=actor,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        summary=summary[:240],
        metadata=metadata or {},
        ip_address=client_ip(request),
    )
