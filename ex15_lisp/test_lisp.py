import time

import pytest

from lisp import LispError, run, to_str


def out(src):
    return to_str(run(src))


@pytest.mark.parametrize(
    "src,expected",
    [
        ("(+ 1 2 3)", 6), ("(- 10 4 3)", 3), ("(- 5)", -5), ("(* 2 3 4)", 24), ("(+)", 0), ("(*)", 1),
        ("(quotient 17 5)", 3), ("(remainder 17 5)", 2), ("(quotient -7 2)", -3), ("(remainder -7 2)", -1),
        ("(quotient 7 -2)", -3), ("-7", -7), ("(+ 1 (* 2 (- 10 3)))", 15),
    ],
)
def test_arithmetic(src, expected):
    value = run(src)
    assert value == expected and type(value) is int


@pytest.mark.parametrize(
    "src,expected",
    [
        ("(< 1 2 3)", True), ("(< 1 3 2)", False), ("(= 2 2 2)", True), ("(>= 3 3 1)", True),
        ("(> 3 2)", True), ("(<= 2 1)", False), ("(not #f)", True), ("(not 0)", False),
        ("#t", True), ("#f", False), ("(null? '())", True), ("(null? '(1))", False),
        ("(pair? '(1))", True), ("(pair? '())", False), ("(pair? 5)", False),
        ("(eq? 'a 'a)", True), ("(eq? 'a 'b)", False), ("(eq? '() '())", True),
        ("(eq? (list 1) (list 1))", False), ("(define l (list 1)) (eq? l l)", True),
        ("(eq? 1000000 1000000)", True), ("(eq? 1 #t)", False), ("(eq? #f #f)", True),
    ],
)
def test_booleans(src, expected):
    assert run(src) is expected


@pytest.mark.parametrize(
    "src,expected",
    [
        ("'(1 2 (3 #t) foo)", "(1 2 (3 #t) foo)"), ("(quote x)", "x"), ("'()", "()"), ("''a", "(quote a)"),
        ("(list 1 (list) 'b)", "(1 () b)"), ("(cons 1 '(2 3))", "(1 2 3)"), ("(car '((1 2) 3))", "(1 2)"),
        ("(cdr '(1 2 3))", "(2 3)"), ("(cdr '(1))", "()"), ("(length '(1 2 3))", "3"),
        ("(lambda (x) x)", "#<procedure>"), ("car", "#<procedure>"), ("(if 0 'yes 'no)", "yes"),
        ("(if '() 'yes 'no)", "yes"), ("(if #f 1)", "()"), ("(begin 1 2 3)", "3"),
    ],
)
def test_values_and_lists(src, expected):
    assert out(src) == expected


def test_define_and_lambda():
    assert run("(define (square x) (* x x)) (square 12)") == 144
    assert run("(define sq (lambda (x) (* x x))) (sq 5)") == 25
    assert run("((lambda (a b) (- a b)) 10 3)") == 7
    assert run("(define x 5)") is None
    assert run("") is None
    assert run("1 2 3") == 3


def test_closures_and_set():
    src = """
    (define (make-counter)
      (let ((n 0))
        (lambda () (set! n (+ n 1)) n)))
    (define c1 (make-counter))
    (define c2 (make-counter))
    (c1) (c1) (c2)
    (list (c1) (c2))
    """
    assert out(src) == "(3 2)"
    assert run("(define x 1) (define (f) (set! x 10)) (f) x") == 10
    assert run("(define (adder n) (lambda (x) (+ x n))) ((adder 3) 4)") == 7


def test_higher_order():
    src = """
    (define (map f l) (if (null? l) '() (cons (f (car l)) (map f (cdr l)))))
    (define (filter p l)
      (cond ((null? l) '())
            ((p (car l)) (cons (car l) (filter p (cdr l))))
            (else (filter p (cdr l)))))
    (map (lambda (x) (* x 10)) (filter (lambda (x) (> x 1)) '(1 2 3)))
    """
    assert out(src) == "(20 30)"


def test_let_cond_and_or():
    assert out("(define x 1) (let ((x 2) (y x)) (list x y))") == "(2 1)"
    assert out("(cond (#f 1) ((= 1 1) 'two 'three) (else 4))") == "three"
    assert out("(cond (#f 1))") == "()"
    assert out("(cond (#f 1) (else 'e))") == "e"
    assert run("(and 1 2 3)") == 3
    assert run("(and 1 #f 3)") is False
    assert run("(or #f 5)") == 5
    assert run("(or)") is False
    assert run("(and)") is True
    assert run("(or 1 (undefined-function))") == 1
    assert run("(and #f (undefined-function))") is False


def test_recursion():
    assert run("(define (fact n) (if (= n 0) 1 (* n (fact (- n 1))))) (fact 20)") == 2432902008176640000
    assert run("(define (fib n) (if (< n 2) n (+ (fib (- n 1)) (fib (- n 2))))) (fib 20)") == 6765


def test_deep_non_tail_recursion():
    assert run("(define (sum n) (if (= n 0) 0 (+ n (sum (- n 1))))) (sum 2000)") == 2001000


def test_tail_calls():
    t0 = time.perf_counter()
    assert run("(define (loop i acc) (if (= i 0) acc (loop (- i 1) (+ acc 1)))) (loop 100000 0)") == 100000
    src = """
    (define (even? n) (if (= n 0) #t (odd? (- n 1))))
    (define (odd? n) (if (= n 0) #f (even? (- n 1))))
    (even? 50000)
    """
    assert run(src) is True
    src = """
    (define (count-down n)
      (cond ((= n 0) 'done)
            (else (let ((m (- n 1))) (begin (and #t (or #f (count-down m))))))))
    (count-down 50000)
    """
    assert out(src) == "done"
    assert time.perf_counter() - t0 < 10.0


def test_comments():
    assert run("; commentaire\n(+ 1 ; au milieu\n 2) ; fin") == 3


def test_fresh_environment():
    run("(define zz 1)")
    with pytest.raises(LispError):
        run("zz")


@pytest.mark.parametrize(
    "src",
    ["foo", "(1 2)", "((lambda (x) x))", "((lambda (x) x) 1 2)", "(car '())", "(cdr '())",
     "(+ 1 #t)", "(< 1 'a)", "(quotient 1 0)", "(remainder 1 0)", "(+ 1 2", ")", "(+ 1 2))",
     "(set! undefined 1)", "()", "(if)", "(cons 1 2)", "(define)", "(lambda x x)", "'", "(-)",
     "(= 1)", "(car 1 2)", "(let ((x)) x)", "(quote)", "(length 5)"],
)
def test_errors(src):
    with pytest.raises(LispError):
        run(src)
