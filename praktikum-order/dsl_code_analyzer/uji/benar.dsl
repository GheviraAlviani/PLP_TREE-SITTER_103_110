CHECK FUNCTION hitung_luas
    PARAMETERS COUNT 2
    PARAMETER panjang TYPE float
    PARAMETER lebar TYPE float
    REQUIRE RETURN
    CONSISTENT VARIABLE luas
    RETURN TYPE float
END

CHECK FUNCTION hitung_diskon
    PARAMETER harga TYPE int
    PARAMETER persen TYPE float
    CONSISTENT VARIABLE potongan
    RETURN TYPE float
END

CHECK CALL hitung_luas
    ARGUMENT 1 TYPE float
    ARGUMENT 2 TYPE float
END
