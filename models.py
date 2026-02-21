"""SQLAlchemy models for the Janitorial Audit App."""

from datetime import datetime, date
from sqlalchemy import Column, Integer, String, Date, DateTime, Text
from database import Base


class Audit(Base):
    """Restroom cleaning audit record."""
    
    __tablename__ = "audits"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Auditor info
    auditor_name = Column(String(100), nullable=False)
    dc_number = Column(Integer, nullable=False, default=6062)
    audit_date = Column(Date, nullable=False, default=date.today)
    warehouse_area = Column(String(50), nullable=True)
    location = Column(String(100), nullable=True)
    
    # Task ratings (1-5 scale)
    # 1=Spotless, 2=Neat, 3=Little Messy, 4=Bit Dirty, 5=Very Unclean
    spot_clean_rating = Column(Integer, nullable=False, default=1)
    spot_clean_comments = Column(Text, nullable=True)
    
    sanitize_rating = Column(Integer, nullable=False, default=1)
    sanitize_comments = Column(Text, nullable=True)
    
    refill_rating = Column(Integer, nullable=False, default=1)
    refill_comments = Column(Text, nullable=True)
    
    polish_rating = Column(Integer, nullable=False, default=1)
    polish_comments = Column(Text, nullable=True)
    
    mop_rating = Column(Integer, nullable=False, default=1)
    mop_comments = Column(Text, nullable=True)
    
    damages_rating = Column(Integer, nullable=False, default=1)
    damages_comments = Column(Text, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    
    @property
    def overall_score(self) -> float:
        """Calculate average rating across all tasks."""
        ratings = [
            self.spot_clean_rating,
            self.sanitize_rating,
            self.refill_rating,
            self.polish_rating,
            self.mop_rating,
            self.damages_rating,
        ]
        return sum(ratings) / len(ratings)
    
    @property
    def overall_status(self) -> str:
        """Get overall status based on average score."""
        score = self.overall_score
        if score <= 1.5:
            return "Excellent"
        elif score <= 2.5:
            return "Good"
        elif score <= 3.5:
            return "Needs Attention"
        elif score <= 4.5:
            return "Poor"
        else:
            return "Critical"
    
    @property
    def status_color(self) -> str:
        """Get Tailwind color class based on status."""
        score = self.overall_score
        if score <= 1.5:
            return "text-green-600 bg-green-50"
        elif score <= 2.5:
            return "text-blue-600 bg-blue-50"
        elif score <= 3.5:
            return "text-yellow-600 bg-yellow-50"
        elif score <= 4.5:
            return "text-orange-600 bg-orange-50"
        else:
            return "text-red-600 bg-red-50"


# Rating scale reference
RATING_SCALE = {
    1: {"label": "Spotless and Organized", "description": "Everything clean and in place, no clutter or messes", "color": "green"},
    2: {"label": "Neat and Tidy", "description": "Organized and stacked properly, nothing out of place", "color": "blue"},
    3: {"label": "A Little Messy", "description": "Slightly disorganized or messy, but mostly clean", "color": "yellow"},
    4: {"label": "A Bit Dirty", "description": "Dirty or stained, but still mostly clean", "color": "orange"},
    5: {"label": "Very Unclean", "description": "Extremely dirty, disorganized, and neglected", "color": "red"},
}

# Warehouse areas
WAREHOUSE_AREAS = [
    "Dairy/Deli",
    "Meat",
    "Produce",
    "Freezer",
    "Grocery",
    "Receiving",
    "Shipping",
    "Office",
    "Break Room",
    "Other",
]

# Audit tasks
AUDIT_TASKS = [
    {"field": "spot_clean", "title": "Spot Clean & Waste Containers", "description": "Empty waste containers and replace liners"},
    {"field": "sanitize", "title": "Sanitize Touch Points", "description": "Clean toilets, urinals, sinks, dispensers, floors, walls, countertops"},
    {"field": "refill", "title": "Refill Dispensers", "description": "Hand sanitizer, soap, tissue, towels, feminine products, batteries"},
    {"field": "polish", "title": "Polish Glass & Mirrors", "description": "Clean glass, mirrors, and bright work"},
    {"field": "mop", "title": "Mop Floors", "description": "Wet mop floor with neutral cleaner"},
    {"field": "damages", "title": "Report Damages", "description": "Report damages, maintenance issues, or plumbing irregularities"},
]
