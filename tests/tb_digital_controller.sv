`timescale 1ns/1ps
module tb_digital_controller;
    logic clk = 0;
    logic reset = 1, enable = 0, input_a = 0, input_b = 0;
    wire y;
    digital_controller dut (.clk(clk), .reset(reset), .enable(enable),
                            .input_a(input_a), .input_b(input_b), .y(y));
    always #5 clk = ~clk; // 100 MHz

    integer fd, rc, id, r, e, a, b, exp;
    integer source_count = 0, source_fail = 0, timing_fail = 0;

    task automatic check_vector(input integer case_id,
                                input bit rst, en, aa, bb, expected);
        @(negedge clk);
        reset = rst; enable = en; input_a = aa; input_b = bb;
        @(posedge clk); #1; // sample after nonblocking assignment
        if (y !== expected) begin
            source_fail++;
            $display("FAIL T%02d R=%b E=%b A=%b B=%b Exp=%b Got=%b", case_id, rst, en, aa, bb, expected, y);
        end else
            $display("PASS T%02d R=%b E=%b A=%b B=%b Exp=%b Got=%b", case_id, rst, en, aa, bb, expected, y);
        source_count++;
    endtask

    task automatic check_timing(input string label, input bit expected);
        if (y !== expected) begin
            timing_fail++;
            $display("FAIL %s Exp=%b Got=%b", label, expected, y);
        end else
            $display("PASS %s Exp=%b Got=%b", label, expected, y);
    endtask

    initial begin
        $dumpfile("evidence/digital_controller.vcd");
        $dumpvars(0, tb_digital_controller);
        fd = $fopen("output/rtl_vectors.txt", "r");
        if (fd == 0) $fatal(1, "Run scripts/validate.py first; vectors are missing");
        rc = $fscanf(fd, "%d %d %d %d %d %d", id, r, e, a, b, exp);
        while (rc == 6) begin
            if ((id != source_count+1) || ((r|e|a|b|exp) & ~1) != 0)
                $fatal(1, "Invalid vector file");
            check_vector(id, r[0], e[0], a[0], b[0], exp[0]);
            rc = $fscanf(fd, "%d %d %d %d %d %d", id, r, e, a, b, exp);
        end
        if (rc != -1 || source_count != 16)
            $fatal(1, "Expected precisely 16 complete source vectors");
        $fclose(fd);

        // Synthetic timing checks: high output, then assert reset between edges.
        @(negedge clk); reset = 0; enable = 1; input_a = 1; input_b = 1;
        @(posedge clk); #1;
        check_timing("SYN_TIMING_HIGH", 1);
        #1; reset = 1; #1;
        check_timing("SYN_SYNC_RESET_HOLD_BEFORE_EDGE", 1);
        @(posedge clk); #1;
        check_timing("SYN_SYNC_RESET_CLEAR_AT_EDGE", 0);
        #1; reset = 0; #1;
        check_timing("SYN_RELEASE_HOLD_BEFORE_EDGE", 0);
        @(posedge clk); #1;
        check_timing("SYN_RELEASE_HIGH_AT_EDGE", 1);
        #1; enable = 0; #1;
        check_timing("SYN_DISABLE_HOLD_BEFORE_EDGE", 1);
        @(posedge clk); #1;
        check_timing("SYN_DISABLE_CLEAR_AT_EDGE", 0);

        $display("RTL source results: %0d/%0d PASS", source_count-source_fail, source_count);
        $display("RTL synthetic timing checks: %0d/7 PASS", 7-timing_fail);
        if (source_fail != 0 || timing_fail != 0) $fatal(1, "RTL verification failed");
        $finish;
    end

    initial begin
        #1000;
        $fatal(1, "Simulation timeout");
    end
endmodule
