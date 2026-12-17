import asyncio
from types import SimpleNamespace

from app.api.routes.v1.documents import _serialize_document
from app.api.routes.v1.publishing import publish_document_as_user
from app.models.user import RoleTypeEnum, StatusEnum


class InMemoryDatabase:
    def add(self, document):
        self.document = document

    def commit(self):
        pass

    def refresh(self, document):
        document.id = "document-id"


def test_professional_document_keeps_file_and_cover_urls_separate():
    db = InMemoryDatabase()
    current_user = SimpleNamespace(
        id="publisher-id",
        roleType=RoleTypeEnum.professional,
        status=StatusEnum.VERIFIED,
        firstName="Awa",
        lastName="Diop",
        isPremium=False,
    )

    document = asyncio.run(
        publish_document_as_user(
            title="Guide",
            category=None,
            domain=None,
            price=None,
            description=None,
            pagesCount=None,
            format="PDF",
            author=None,
            publicationYear=None,
            publisher=None,
            associatedCourse=None,
            edition=None,
            referenceKey=None,
            tags=None,
            file=None,
            db=db,
            current_user=current_user,
            documentUrlString=None,
            fileUrl=None,
            externalUrl="https://files.example.org/guide.pdf",
            imageUrl="https://images.example.org/cover.jpg",
            previewUrl=None,
        )
    )

    assert document.fileUrl == "https://files.example.org/guide.pdf"
    assert document.previewUrl == "https://images.example.org/cover.jpg"
    assert document.authorDetails == {"name": "Awa Diop"}


def test_document_author_defaults_to_publisher_name():
    document = SimpleNamespace(
        id="document-id",
        authorId="publisher-id",
        authorDetails=None,
        fileUrl="https://files.example.org/guide.pdf",
        previewUrl="https://images.example.org/cover.jpg",
    )
    publisher = SimpleNamespace(
        id="publisher-id",
        firstName="Awa",
        lastName="Diop",
        avatarUrl=None,
        roleType=RoleTypeEnum.professional,
        jobTitle="Data Scientist",
        institutionType=None,
    )

    payload = _serialize_document(document, publisher)

    assert payload["authorDetails"]["name"] == "Awa Diop"
    assert payload["fileUrl"] == "https://files.example.org/guide.pdf"
    assert payload["previewUrl"] == "https://images.example.org/cover.jpg"


def test_legacy_cover_url_is_not_exposed_as_document_download():
    cover_url = "https://res.cloudinary.com/example/image/upload/cover.jpg"
    document = SimpleNamespace(
        id="document-id",
        authorId="publisher-id",
        authorDetails=None,
        format="PDF",
        fileUrl=cover_url,
        previewUrl=None,
    )

    payload = _serialize_document(document)

    assert payload["fileUrl"] is None
    assert payload["previewUrl"] == cover_url


def test_cloudinary_pdf_url_remains_a_document_download():
    file_url = "https://res.cloudinary.com/example/image/upload/guide.pdf"
    document = SimpleNamespace(
        id="document-id",
        authorId="publisher-id",
        authorDetails=None,
        format="PDF",
        fileUrl=file_url,
        previewUrl=None,
    )

    payload = _serialize_document(document)

    assert payload["fileUrl"] == file_url
    assert payload["previewUrl"] is None
