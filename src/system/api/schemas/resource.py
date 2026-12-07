from pydantic import BaseModel, field_validator



class ResourceResponse(BaseModel):
  id: int
  title: str
  description: str
  theme: str
  media_type: str
  age_range: tuple[int, int]
  link: str
  license: str

  @field_validator('age_range')
  @classmethod
  def validate_age_range(cls, value: tuple[int, int]) -> tuple[int, int]:
    if value[0] > value[1]:
      raise ValueError('age_range minimum must not exceed maximum')

    return value
