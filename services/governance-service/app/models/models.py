from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database.database import Base


class Repository(Base):
    __tablename__ = "repositories"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    project_id = Column(String, nullable=False)
    project_name = Column(String, nullable=False)
    default_branch = Column(String)
    is_disabled = Column(Boolean, default=False)
    web_url = Column(String)
    updated_at = Column(DateTime)
    assessments = relationship("Assessment", back_populates="repository", cascade="all, delete-orphan")


class Assessment(Base):
    __tablename__ = "assessments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    repository_id = Column(String, ForeignKey("repositories.id", ondelete="CASCADE"), nullable=False)
    score = Column(Float, nullable=False)
    grade = Column(String, nullable=False)
    status = Column(String, nullable=False)
    assessed_at = Column(DateTime, nullable=False)
    policy_count = Column(Integer, nullable=False)
    evaluated_rules = Column(Integer, nullable=False, default=0)
    passed_rules = Column(Integer, nullable=False, default=0)
    failed_rules = Column(Integer, nullable=False, default=0)
    rules_requiring_review = Column(Integer, nullable=False, default=0)
    provisional = Column(Boolean, nullable=False, default=False)
    rule_config_version = Column(String, nullable=True)
    applied_weights = Column(Text, nullable=True)
    rule_contributions = Column(Text, nullable=True)
    total_applicable_weight = Column(Float, nullable=True)
    earned_weight = Column(Float, nullable=True)
    methodology = Column(Text, nullable=True)
    explanation = Column(Text, nullable=True)
    repository = relationship("Repository", back_populates="assessments")
    findings = relationship("Finding", back_populates="assessment", cascade="all, delete-orphan")


class Finding(Base):
    __tablename__ = "findings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    assessment_id = Column(Integer, ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False)
    rule_id = Column(String, nullable=False)
    rule_name = Column(String, nullable=False, default="")
    repository_name = Column(String, nullable=False, default="")
    status = Column(String, nullable=False, default="NEEDS_REVIEW")
    severity = Column(String, nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    recommendation = Column(Text, nullable=False)
    weight = Column(Float, nullable=True)
    contribution = Column(Float, nullable=True)
    assessment = relationship("Assessment", back_populates="findings")
