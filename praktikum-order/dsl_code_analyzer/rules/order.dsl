CHECK FUNCTION add_item
    PARAMETERS COUNT 2
    PARAMETER quantity TYPE int
END

CHECK FUNCTION apply_discount
    PARAMETER percentage TYPE float
END

CHECK FUNCTION calculate_tax
    PARAMETERS COUNT 1
    PARAMETER tax_rate TYPE float
    REQUIRE RETURN
END

CHECK CALL calculate_tax
    ARGUMENT 1 TYPE float
END

CHECK FUNCTION calculate_bulk_price
    PARAMETER discount TYPE float
    CONSISTENT VARIABLE total
    RETURN TYPE float
END
