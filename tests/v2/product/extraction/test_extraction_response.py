import pytest

from mindee.input import LocalResponse
from mindee.v2 import ExtractionResponse
from mindee.v2.parsing.inference.field import (
    FieldConfidence,
    InferenceFields,
    ListField,
    ObjectField,
    SimpleField,
)
from mindee.v2.parsing.inference.field.base_field import FieldType
from mindee.v2.parsing.inference.inference_active_options import InferenceActiveOptions
from mindee.v2.parsing.inference.inference_file import InferenceFile
from mindee.v2.parsing.inference.inference_job import InferenceJob
from mindee.v2.parsing.inference.inference_model import InferenceModel
from mindee.v2.parsing.inference.rag_metadata import RAGMetadata
from mindee.v2.parsing.inference.raw_text import RawText
from mindee.v2.parsing.inference.raw_text_page import RawTextPage
from mindee.v2.product.extraction import ExtractionInference
from tests.utils import V2_PRODUCT_PATH


def _load_response(file_path: str) -> ExtractionResponse:
    local_response = LocalResponse(V2_PRODUCT_PATH / "extraction" / file_path)
    return local_response.deserialize_response(ExtractionResponse)


def _test_simple_field_string(field: SimpleField) -> None:
    assert field is not None
    assert field.value == field.string_value
    with pytest.raises(ValueError, match="not a number"):
        _ = field.float_value
    with pytest.raises(ValueError, match="not a boolean"):
        _ = field.boolean_value
    assert isinstance(field.locations, list)


def _test_object_sub_field_simple_string(
    field_name: str, sub_field: SimpleField
) -> None:
    assert field_name.startswith("subfield_")
    _test_simple_field_string(sub_field)


@pytest.mark.v2
def test_financial_document_when_empty_must_have_valid_properties():
    """All properties are valid."""
    response = _load_response("financial_document/blank.json")
    fields = response.inference.result.fields

    assert len(fields) == 21, "Expected 21 fields"

    taxes_list = fields.get_list_field("taxes")
    assert taxes_list is not None, "'taxes' must be a ListField"
    assert len(taxes_list.items) == 0, "'taxes' list must be empty"

    supplier_obj = fields.get_object_field("supplier_address")
    assert supplier_obj is not None, "'supplier_address' must be an ObjectField"

    getters = {
        FieldType.LIST: fields.get_list_field,
        FieldType.OBJECT: fields.get_object_field,
        FieldType.SIMPLE: fields.get_simple_field,
    }
    for key, value in fields.items():
        if value is None:
            continue
        for field_type, getter in getters.items():
            if value.field_type == field_type:
                assert getter(key) is value, f"{key} - {field_type.value} expected"
            else:
                with pytest.raises(ValueError, match=f"Field {key} is not"):
                    getter(key)


@pytest.mark.v2
def test_financial_document_when_complete_must_have_valid_properties():
    """Every exposed property is valid and consistent."""
    response = _load_response("financial_document/complete.json")
    inference = response.inference
    assert isinstance(inference, ExtractionInference)
    assert inference.id == "12345678-1234-1234-1234-123456789abc"

    job = inference.job
    assert isinstance(job, InferenceJob)
    assert job.id == "12345678-1234-1234-1234-jobid1234567"

    model = inference.model
    assert isinstance(model, InferenceModel), "Model must not be null"
    assert model.id == "12345678-1234-1234-1234-123456789abc"

    file = inference.file
    assert isinstance(file, InferenceFile)
    assert file.name == "complete.jpg"
    assert file.page_count == 1
    assert file.mime_type == "image/jpeg"
    assert file.alias is None

    fields = inference.result.fields
    assert len(fields) == 21
    assert not inference.result.raw_text

    date = fields.get_simple_field("date")
    assert date.value == "2019-11-02"

    # list of objects
    taxes_list = fields.get_list_field("taxes")
    assert taxes_list is not None
    assert len(taxes_list.items) == 1
    tax_item_obj = taxes_list.object_items[0]
    assert tax_item_obj is not None
    assert len(tax_item_obj.fields) == 3
    base_tax = tax_item_obj.fields.get_simple_field("base")
    assert base_tax.value == 31.5
    assert base_tax.float_value == 31.5
    assert str(taxes_list)

    # single object
    supplier_obj = fields.get_object_field("supplier_address")
    assert supplier_obj is not None
    assert len(supplier_obj.fields) == 9
    country = supplier_obj.fields.get_simple_field("country")
    assert country is not None
    assert country.value == "USA"
    assert str(country) == "USA"
    assert str(supplier_obj)

    customer_addr = fields.get_object_field("customer_address")
    city = customer_addr.fields.get_simple_field("city")
    assert city.value == "New York", "City mismatch"

    active_options = inference.active_options
    assert isinstance(active_options, InferenceActiveOptions)
    assert active_options.confidence is False
    assert active_options.rag is False
    assert active_options.raw_text is False
    assert active_options.text_context is False
    assert active_options.polygon is False


@pytest.mark.v2
def test_financial_document_with_coordinates_must_expose_polygon_and_confidence_comparisons():
    """Exposes polygon coordinates and confidence comparisons."""
    response = _load_response("financial_document/complete_with_coordinates.json")
    assert response.inference is not None

    date_field = response.inference.result.fields.get_simple_field("date")
    assert date_field.locations is not None
    assert date_field.locations[0] is not None
    assert date_field.locations[0].page == 0

    polygon = date_field.locations[0].polygon
    coords = list(polygon)
    assert len(coords) == 4

    assert coords[0].x == pytest.approx(0.948979073166918, abs=1e-9)
    assert coords[0].y == pytest.approx(0.23097924535067715, abs=1e-9)

    assert coords[1].x == pytest.approx(0.85422, abs=1e-9)
    assert coords[1].y == pytest.approx(0.230072, abs=1e-9)

    assert coords[2].x == pytest.approx(0.8540899268330819, abs=1e-9)
    assert coords[2].y == pytest.approx(0.24365775464932288, abs=1e-9)

    assert coords[3].x == pytest.approx(0.948849, abs=1e-9)
    assert coords[3].y == pytest.approx(0.244565, abs=1e-9)

    confidence = date_field.confidence
    assert confidence == FieldConfidence.MEDIUM
    assert str(confidence) == "Medium"
    assert int(confidence) == 2

    assert confidence > FieldConfidence.LOW
    assert confidence >= FieldConfidence.LOW
    assert confidence >= FieldConfidence.MEDIUM
    assert confidence <= FieldConfidence.MEDIUM
    assert confidence <= FieldConfidence.CERTAIN
    assert confidence < FieldConfidence.CERTAIN


@pytest.mark.v2
def test_deep_nested_fields_must_expose_correct_types():
    """All nested structures are typed correctly."""
    response = _load_response("deep_nested_fields.json")
    inference = response.inference
    assert isinstance(inference, ExtractionInference)

    root = inference.result.fields
    assert isinstance(root.get_simple_field("field_simple"), SimpleField)
    assert isinstance(root.get_object_field("field_object"), ObjectField)

    field_object = root.get_object_field("field_object")
    assert isinstance(field_object.get_object_field("sub_object_object"), ObjectField)
    lvl1 = field_object.fields
    assert isinstance(lvl1.get_list_field("sub_object_list"), ListField)
    assert isinstance(lvl1.get_object_field("sub_object_object"), ObjectField)
    assert len(lvl1.get_object_field("sub_object_object").list_fields) == 1
    assert len(lvl1.get_object_field("sub_object_object").object_fields) == 1
    assert (
        len(
            lvl1.get_object_field("sub_object_object")
            .get_list_field("sub_object_object_sub_object_list")
            .items
        )
        == 1
    )
    assert (
        lvl1.get_object_field("sub_object_object")
        .get_simple_field("sub_object_object_sub_object_simple")
        .string_value
        == "value_6"
    )

    sub_object_object = lvl1.get_object_field("sub_object_object")
    lvl2 = sub_object_object.fields
    assert isinstance(
        lvl2.get_list_field("sub_object_object_sub_object_list"), ListField
    )

    nested_list = lvl2.get_list_field("sub_object_object_sub_object_list")
    items = nested_list.items
    assert len(items) > 0
    assert isinstance(items[0], ObjectField)

    first_item = nested_list.object_items[0]
    deep_simple = first_item.fields.get_simple_field(
        "sub_object_object_sub_object_list_simple"
    )
    assert deep_simple.value == "value_9"


@pytest.mark.v2
def test_standard_field_types_must_expose_file_values():
    """File properties are exposed."""
    response = _load_response("standard_field_types.json")
    inference = response.inference
    assert isinstance(inference, ExtractionInference)

    file = inference.file
    assert isinstance(file, InferenceFile)
    assert file.name == "test-file-name.jpg"
    assert file.mime_type == "image/jpeg"
    assert file.page_count == 1
    assert file.alias is None


@pytest.mark.v2
def test_standard_field_types_must_expose_simple_field_values():
    """Simple fields are recognised."""
    response = _load_response("standard_field_types.json")
    inference = response.inference
    assert isinstance(inference, ExtractionInference)

    fields = inference.result.fields

    assert isinstance(fields.get_simple_field("field_simple_string"), SimpleField)

    field_simple_string = fields.get_simple_field("field_simple_string")
    _test_simple_field_string(field_simple_string)
    assert field_simple_string.confidence == FieldConfidence.CERTAIN
    assert len(field_simple_string.locations) == 1
    assert str(field_simple_string) == "field_simple_string-value"

    field_simple_float = fields.get_simple_field("field_simple_float")
    assert field_simple_float is not None
    assert isinstance(field_simple_float.value, float)
    assert field_simple_float.value == field_simple_float.float_value
    assert field_simple_float.float_value == 1.1
    with pytest.raises(ValueError, match="not a string"):
        _ = field_simple_float.string_value
    with pytest.raises(ValueError, match="not a boolean"):
        _ = field_simple_float.boolean_value
    assert field_simple_float.confidence == FieldConfidence.HIGH

    field_simple_int = fields.get_simple_field("field_simple_int")
    assert field_simple_int is not None
    assert isinstance(field_simple_int.value, float)
    assert field_simple_int.value == field_simple_int.float_value
    assert field_simple_int.float_value == 12.0
    assert field_simple_int.confidence == FieldConfidence.MEDIUM
    with pytest.raises(ValueError, match="not a string"):
        _ = field_simple_int.string_value

    field_simple_zero = fields.get_simple_field("field_simple_zero")
    assert field_simple_zero is not None
    assert field_simple_zero.confidence == FieldConfidence.LOW
    assert isinstance(field_simple_zero.value, float)
    assert field_simple_zero.float_value == 0.0
    with pytest.raises(ValueError, match="not a string"):
        _ = field_simple_zero.string_value
    with pytest.raises(ValueError, match="not a boolean"):
        _ = field_simple_zero.boolean_value

    field_simple_bool = fields.get_simple_field("field_simple_bool")
    assert field_simple_bool is not None
    assert isinstance(field_simple_bool.value, bool)
    assert field_simple_bool.value == field_simple_bool.boolean_value
    assert str(field_simple_bool) == "True"
    with pytest.raises(ValueError, match="not a string"):
        _ = field_simple_bool.string_value
    with pytest.raises(ValueError, match="not a number"):
        _ = field_simple_bool.float_value

    field_simple_null = fields.get_simple_field("field_simple_null")
    assert field_simple_null is not None
    assert field_simple_null.value is None
    assert field_simple_null.string_value is None
    assert field_simple_null.boolean_value is None
    assert field_simple_null.float_value is None
    assert str(field_simple_null) == ""


@pytest.mark.v2
def test_standard_field_types_must_expose_simple_list_field_values():
    """Simple list fields are recognised."""
    response = _load_response("standard_field_types.json")
    inference = response.inference
    assert isinstance(inference, ExtractionInference)

    fields = inference.result.fields

    list_field = fields.get_list_field("field_simple_list")
    assert list_field is not None

    # Low level access
    items = list_field.items
    assert len(items) == 2
    first_item = items[0]
    assert isinstance(first_item, SimpleField)
    assert first_item.confidence == FieldConfidence.MEDIUM
    assert isinstance(first_item.value, str)
    for item in items:
        assert isinstance(item, SimpleField)
        _test_simple_field_string(item)
        assert len(item.locations) == 1

    # High level (typed) access
    simple_items = list_field.simple_items
    assert len(simple_items) == 2
    first_simple_item = simple_items[0]
    assert first_simple_item.confidence == FieldConfidence.MEDIUM
    for item_field in simple_items:
        _test_simple_field_string(item_field)
        assert len(item_field.locations) == 1

    with pytest.raises(ValueError, match="not an object field"):
        _ = list_field.object_items


@pytest.mark.v2
def test_standard_field_types_must_expose_object_field_values():
    """Simple / object / list variants are recognised."""
    response = _load_response("standard_field_types.json")
    inference = response.inference
    assert isinstance(inference, ExtractionInference)

    fields = inference.result.fields

    field_object = fields.get_object_field("field_object")
    assert field_object is not None

    sub_fields_dynamic = field_object.fields
    assert isinstance(sub_fields_dynamic, InferenceFields)
    assert len(sub_fields_dynamic) == 2
    dynamic_subfield_1 = sub_fields_dynamic.get_simple_field("subfield_1")
    assert isinstance(dynamic_subfield_1.value, str)
    assert dynamic_subfield_1.confidence == FieldConfidence.HIGH
    for field_name, value in sub_fields_dynamic.items():
        assert isinstance(value, SimpleField)
        _test_object_sub_field_simple_string(field_name, value)

    sub_fields_simple = field_object.simple_fields
    assert len(sub_fields_simple) == 2
    simple_subfield_1 = sub_fields_simple["subfield_1"]
    assert simple_subfield_1.confidence == FieldConfidence.HIGH
    for field_name, sub_field in sub_fields_simple.items():
        _test_object_sub_field_simple_string(field_name, sub_field)


@pytest.mark.v2
def test_standard_field_types_must_expose_object_list_field_values():
    """Object list fields are recognised."""
    response = _load_response("standard_field_types.json")
    inference = response.inference
    assert isinstance(inference, ExtractionInference)

    fields = inference.result.fields

    list_field = fields.get_list_field("field_object_list")
    assert list_field is not None

    items = list_field.items
    assert len(items) == 2
    first_item = items[0]
    assert isinstance(first_item, ObjectField)
    assert (
        first_item.fields.get_simple_field("subfield_1").confidence
        == FieldConfidence.LOW
    )
    for item in items:
        assert isinstance(item, ObjectField)
        assert len(item.fields) == 2

    object_items = list_field.object_items
    assert len(object_items) == 2
    first_object_item = object_items[0]
    assert (
        first_object_item.simple_fields["subfield_1"].confidence == FieldConfidence.LOW
    )
    for item_field in object_items:
        assert item_field is not None
        item_fields = item_field.simple_fields
        assert len(item_fields) == 2
        item_sub_fields = item_field.fields
        item_subfield_1 = item_sub_fields.get_simple_field("subfield_1")
        assert isinstance(item_subfield_1.value, str)
        for field_name, subfield in item_fields.items():
            _test_object_sub_field_simple_string(field_name, subfield)

    with pytest.raises(ValueError, match="not a simple field"):
        _ = list_field.simple_items


@pytest.mark.v2
def test_standard_field_types_must_have_locations():
    """Confidence and locations are usable."""
    response = _load_response("standard_field_types.json")
    inference = response.inference
    assert isinstance(inference, ExtractionInference)

    fields = inference.result.fields

    field_simple_string = fields.get_simple_field("field_simple_string")
    confidence = field_simple_string.confidence
    is_certain = confidence == FieldConfidence.CERTAIN
    assert is_certain
    assert int(confidence) == 4
    assert confidence >= FieldConfidence.CERTAIN
    assert confidence > FieldConfidence.MEDIUM
    assert confidence <= FieldConfidence.CERTAIN
    assert not confidence < FieldConfidence.CERTAIN

    locations = field_simple_string.locations
    assert len(locations) == 1
    location = locations[0]

    polygon = location.polygon
    coords = list(polygon)
    assert len(coords) == 4
    top_x = coords[0].x
    assert top_x == 0.0

    center = polygon.centroid
    assert center.x == pytest.approx(0.5, abs=0.00001)

    page_index = location.page
    assert page_index == 0


@pytest.mark.v2
def test_rst_output_must_be_valid():
    """RST output is valid."""
    response = _load_response("standard_field_types.json")
    rst_path = V2_PRODUCT_PATH / "extraction" / "standard_field_types.rst"
    assert str(response) == rst_path.read_text(encoding="utf-8")


@pytest.mark.v2
def test_raw_text_when_activated_must_expose_properties():
    """Raw texts option is parsed and exposed."""
    response = _load_response("raw_texts.json")
    inference = response.inference
    assert isinstance(inference, ExtractionInference)

    active_options = inference.active_options
    assert isinstance(active_options, InferenceActiveOptions)
    assert active_options.rag is False
    assert active_options.raw_text is True
    assert active_options.polygon is False
    assert active_options.confidence is False
    assert active_options.text_context is False
    assert active_options.data_schema.replace is False

    assert inference.result.rag is None

    raw_text = inference.result.raw_text
    assert isinstance(raw_text, RawText)
    assert len(raw_text.pages) == 2

    for page in raw_text.pages:
        assert isinstance(page, RawTextPage)
        assert page.content is not None
        assert len(page.content) > 0

    first = raw_text.pages[0]
    assert first.content == "This is the raw text of the first page..."


@pytest.mark.v2
def test_rag_when_matched_must_expose_properties():
    """RAG metadata is exposed when matched."""
    response = _load_response("rag_matched.json")
    inference = response.inference
    assert isinstance(inference, ExtractionInference)

    rag = inference.result.rag
    assert isinstance(rag, RAGMetadata)
    assert rag.retrieved_document_id == "12345abc-1234-1234-1234-123456789abc"
    assert inference.active_options.rag is True


@pytest.mark.v2
def test_rag_when_not_matched_must_expose_properties():
    """RAG metadata is exposed when not matched."""
    response = _load_response("rag_not_matched.json")
    inference = response.inference
    assert isinstance(inference, ExtractionInference)

    rag = inference.result.rag
    assert isinstance(rag, RAGMetadata)
    assert rag.retrieved_document_id is None
    assert inference.active_options.rag is True


@pytest.mark.v2
def test_text_context_must_be_present_and_true():
    """Text context is present and true when enabled."""
    resp = _load_response("text_context_enabled.json")
    inference = resp.inference
    assert isinstance(inference, ExtractionInference)
    assert inference.active_options.text_context is True


@pytest.mark.v2
def test_data_schema_must_be_present_and_true():
    """Data schema is present and true when enabled."""
    resp = _load_response("data_schema_replace.json")
    inference = resp.inference
    assert isinstance(inference, ExtractionInference)
    fields = inference.result.fields
    assert fields.get_simple_field("test_replace").string_value == "a test value"

    assert inference.active_options.data_schema.replace is True


@pytest.mark.v2
def test_postprocessing_all_filled_must_deserialize_successfully():
    """Computed fields deserialize successfully when all are filled."""
    response = _load_response("postprocessing/response_all_filled.json")
    inference = response.inference
    assert isinstance(inference, ExtractionInference)

    computed_fields = inference.result.computed_fields
    assert computed_fields is not None
    assert len(computed_fields) == 5
    assert computed_fields.get_simple_field("is_adult").value is True
    assert (
        computed_fields.get_simple_field("complete_address").value
        == "123 ANY STREET, TORONTO, ON, MOM OMO, Canada"
    )
    assert computed_fields.get_simple_field("days_valid").value == -924.0
    assert len(computed_fields.get_list_field("given_names_list").items) == 2

    holder = computed_fields.get_object_field("holder")
    assert holder is not None
    assert len(holder.get_list_field("given_names").items) == 2
    assert holder.get_list_field("given_names").simple_items[0].value == "JANE"
    assert holder.get_simple_field("surnames").value == "DOE"
    assert holder.get_simple_field("date_of_birth").value == "1975-11-20"
    assert holder.get_simple_field("age").value == 51.0
    assert (
        holder.get_object_field("details").get_simple_field("city").value == "TORONTO"
    )

    rst_path = (
        V2_PRODUCT_PATH / "extraction" / "postprocessing" / "response_all_filled.rst"
    )
    assert str(response) == rst_path.read_text(encoding="utf-8")


@pytest.mark.v2
def test_postprocessing_one_error_must_expose_error_details():
    """Computed field error details are exposed."""
    response = _load_response("postprocessing/response_errors.json")
    inference = response.inference
    assert isinstance(inference, ExtractionInference)

    computed_fields = inference.result.computed_fields
    assert computed_fields is not None
    assert len(computed_fields) == 5

    error_field = computed_fields.get_simple_field("complete_address")
    assert error_field.value is None
    assert error_field.error is not None
    assert error_field.error.code == "POSTPROC-001"
    assert error_field.error.title == "Postprocessing Input Error"
    assert "no populated components" in error_field.error.detail

    holder_field = computed_fields.get_object_field("holder")
    assert len(holder_field.fields) == 0
    assert holder_field.error is not None
    assert holder_field.error.code == "POSTPROC-002"
    assert holder_field.error.title == "Postprocessing Execution Error"
    assert "compute object" in holder_field.error.detail
