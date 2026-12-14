"""Composition root: create service objects from the current configuration."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from config.settings import AppSettings
from core.embeddings import SentenceTransformerEmbedder
from core.llm_client import OllamaClient
from core.retriever import SecureRetriever
from core.vector_store import ChromaVectorStore
from security.access_control import AccessController
from security.prompt_injection import PromptInjectionDetector
from security.sensitive_data import SensitiveDataScanner
from security.security_logger import SecurityLogger
from services.document_service import DocumentService
from services.metadata_store import MetadataStore
from core.rag_pipeline import RagPipeline
from utils.helpers import ensure_data_directories


@dataclass
class ApplicationServices:
    settings: AppSettings
    metadata_store: MetadataStore
    security_logger: SecurityLogger
    access_control: AccessController
    vector_store: ChromaVectorStore
    embedder: SentenceTransformerEmbedder
    llm: OllamaClient
    document_service: DocumentService
    rag_pipeline: RagPipeline


def build_services(settings: AppSettings, workspace_id: str) -> ApplicationServices:
    ensure_data_directories(settings.data_dir)
    metadata_store = MetadataStore(settings.metadata_db_path)
    security_logger = SecurityLogger(metadata_store, settings.logs_dir)
    access_control = AccessController(metadata_store, security_logger)
    access_control.validate_workspace(workspace_id)
    vector_store = ChromaVectorStore(settings.chroma_dir, embedding_model=settings.embedding_model)
    embedder = SentenceTransformerEmbedder(settings.embedding_model, settings.embedding_download_enabled)
    llm = OllamaClient(settings.ollama_base_url, settings.ollama_model, settings.request_timeout_seconds)
    injection_detector = PromptInjectionDetector(settings.prompt_sensitivity)
    sensitive_scanner = SensitiveDataScanner(settings.extra_sensitive_patterns)
    retriever = SecureRetriever(vector_store, access_control)
    document_service = DocumentService(
        settings, metadata_store, embedder, vector_store, access_control,
        injection_detector, sensitive_scanner, security_logger,
    )
    rag_pipeline = RagPipeline(
        settings, embedder, retriever, llm, injection_detector, sensitive_scanner, security_logger,
    )
    return ApplicationServices(
        settings, metadata_store, security_logger, access_control, vector_store,
        embedder, llm, document_service, rag_pipeline,
    )
