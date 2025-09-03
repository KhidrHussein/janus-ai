# Generated from COBOL85Parser.g4 by ANTLR 4.13.2
from antlr4 import *
if "." in __name__:
    from .COBOL85Parser import COBOL85Parser
else:
    from COBOL85Parser import COBOL85Parser

# This class defines a complete generic visitor for a parse tree produced by COBOL85Parser.

class COBOL85ParserVisitor(ParseTreeVisitor):

    # Visit a parse tree produced by COBOL85Parser#startRule.
    def visitStartRule(self, ctx:COBOL85Parser.StartRuleContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#compilationUnit.
    def visitCompilationUnit(self, ctx:COBOL85Parser.CompilationUnitContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#identificationDivision.
    def visitIdentificationDivision(self, ctx:COBOL85Parser.IdentificationDivisionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#programIdParagraph.
    def visitProgramIdParagraph(self, ctx:COBOL85Parser.ProgramIdParagraphContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#programName.
    def visitProgramName(self, ctx:COBOL85Parser.ProgramNameContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#authorParagraph.
    def visitAuthorParagraph(self, ctx:COBOL85Parser.AuthorParagraphContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#installationParagraph.
    def visitInstallationParagraph(self, ctx:COBOL85Parser.InstallationParagraphContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#dateWrittenParagraph.
    def visitDateWrittenParagraph(self, ctx:COBOL85Parser.DateWrittenParagraphContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#dateCompiledParagraph.
    def visitDateCompiledParagraph(self, ctx:COBOL85Parser.DateCompiledParagraphContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#securityParagraph.
    def visitSecurityParagraph(self, ctx:COBOL85Parser.SecurityParagraphContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#environmentDivision.
    def visitEnvironmentDivision(self, ctx:COBOL85Parser.EnvironmentDivisionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#configurationSection.
    def visitConfigurationSection(self, ctx:COBOL85Parser.ConfigurationSectionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#sourceComputerParagraph.
    def visitSourceComputerParagraph(self, ctx:COBOL85Parser.SourceComputerParagraphContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#objectComputerParagraph.
    def visitObjectComputerParagraph(self, ctx:COBOL85Parser.ObjectComputerParagraphContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#repositoryParagraph.
    def visitRepositoryParagraph(self, ctx:COBOL85Parser.RepositoryParagraphContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#computerClause.
    def visitComputerClause(self, ctx:COBOL85Parser.ComputerClauseContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#specialNamesParagraph.
    def visitSpecialNamesParagraph(self, ctx:COBOL85Parser.SpecialNamesParagraphContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#specialNamesClause.
    def visitSpecialNamesClause(self, ctx:COBOL85Parser.SpecialNamesClauseContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#specialNameIs.
    def visitSpecialNameIs(self, ctx:COBOL85Parser.SpecialNameIsContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#inputOutputSection.
    def visitInputOutputSection(self, ctx:COBOL85Parser.InputOutputSectionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#fileControlParagraph.
    def visitFileControlParagraph(self, ctx:COBOL85Parser.FileControlParagraphContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#fileControlEntry.
    def visitFileControlEntry(self, ctx:COBOL85Parser.FileControlEntryContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#fileName.
    def visitFileName(self, ctx:COBOL85Parser.FileNameContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#assignmentName.
    def visitAssignmentName(self, ctx:COBOL85Parser.AssignmentNameContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#organizationMode.
    def visitOrganizationMode(self, ctx:COBOL85Parser.OrganizationModeContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#accessMode.
    def visitAccessMode(self, ctx:COBOL85Parser.AccessModeContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#recordKey.
    def visitRecordKey(self, ctx:COBOL85Parser.RecordKeyContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#alternateRecordKey.
    def visitAlternateRecordKey(self, ctx:COBOL85Parser.AlternateRecordKeyContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#password.
    def visitPassword(self, ctx:COBOL85Parser.PasswordContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#fileStatus.
    def visitFileStatus(self, ctx:COBOL85Parser.FileStatusContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#ioControlParagraph.
    def visitIoControlParagraph(self, ctx:COBOL85Parser.IoControlParagraphContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#runcellClause.
    def visitRuncellClause(self, ctx:COBOL85Parser.RuncellClauseContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#multipleFileClause.
    def visitMultipleFileClause(self, ctx:COBOL85Parser.MultipleFileClauseContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#sameAreaClause.
    def visitSameAreaClause(self, ctx:COBOL85Parser.SameAreaClauseContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#dataDivision.
    def visitDataDivision(self, ctx:COBOL85Parser.DataDivisionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#fileSection.
    def visitFileSection(self, ctx:COBOL85Parser.FileSectionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#fileDescriptionEntry.
    def visitFileDescriptionEntry(self, ctx:COBOL85Parser.FileDescriptionEntryContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#reportName.
    def visitReportName(self, ctx:COBOL85Parser.ReportNameContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#workingStorageSection.
    def visitWorkingStorageSection(self, ctx:COBOL85Parser.WorkingStorageSectionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#localStorageSection.
    def visitLocalStorageSection(self, ctx:COBOL85Parser.LocalStorageSectionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#linkageSection.
    def visitLinkageSection(self, ctx:COBOL85Parser.LinkageSectionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#dataDescriptionEntry.
    def visitDataDescriptionEntry(self, ctx:COBOL85Parser.DataDescriptionEntryContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#dataDescriptionEntryFormat1.
    def visitDataDescriptionEntryFormat1(self, ctx:COBOL85Parser.DataDescriptionEntryFormat1Context):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#dataDescriptionEntryFormat2.
    def visitDataDescriptionEntryFormat2(self, ctx:COBOL85Parser.DataDescriptionEntryFormat2Context):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#dataDescriptionEntryFormat3.
    def visitDataDescriptionEntryFormat3(self, ctx:COBOL85Parser.DataDescriptionEntryFormat3Context):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#pictureClause.
    def visitPictureClause(self, ctx:COBOL85Parser.PictureClauseContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#pictureString.
    def visitPictureString(self, ctx:COBOL85Parser.PictureStringContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#usageClause.
    def visitUsageClause(self, ctx:COBOL85Parser.UsageClauseContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#usageType.
    def visitUsageType(self, ctx:COBOL85Parser.UsageTypeContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#valueClause.
    def visitValueClause(self, ctx:COBOL85Parser.ValueClauseContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#occursClause.
    def visitOccursClause(self, ctx:COBOL85Parser.OccursClauseContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#signClause.
    def visitSignClause(self, ctx:COBOL85Parser.SignClauseContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#syncClause.
    def visitSyncClause(self, ctx:COBOL85Parser.SyncClauseContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#justifiedClause.
    def visitJustifiedClause(self, ctx:COBOL85Parser.JustifiedClauseContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#blankClause.
    def visitBlankClause(self, ctx:COBOL85Parser.BlankClauseContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#indexedClause.
    def visitIndexedClause(self, ctx:COBOL85Parser.IndexedClauseContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#dataName.
    def visitDataName(self, ctx:COBOL85Parser.DataNameContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#levelNumber.
    def visitLevelNumber(self, ctx:COBOL85Parser.LevelNumberContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#procedureDivision.
    def visitProcedureDivision(self, ctx:COBOL85Parser.ProcedureDivisionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#sectionDeclarative.
    def visitSectionDeclarative(self, ctx:COBOL85Parser.SectionDeclarativeContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#section.
    def visitSection(self, ctx:COBOL85Parser.SectionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#sectionName.
    def visitSectionName(self, ctx:COBOL85Parser.SectionNameContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#paragraph.
    def visitParagraph(self, ctx:COBOL85Parser.ParagraphContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#paragraphName.
    def visitParagraphName(self, ctx:COBOL85Parser.ParagraphNameContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#statement.
    def visitStatement(self, ctx:COBOL85Parser.StatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#addStatement.
    def visitAddStatement(self, ctx:COBOL85Parser.AddStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#callStatement.
    def visitCallStatement(self, ctx:COBOL85Parser.CallStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#closeStatement.
    def visitCloseStatement(self, ctx:COBOL85Parser.CloseStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#computeStatement.
    def visitComputeStatement(self, ctx:COBOL85Parser.ComputeStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#continueStatement.
    def visitContinueStatement(self, ctx:COBOL85Parser.ContinueStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#deleteStatement.
    def visitDeleteStatement(self, ctx:COBOL85Parser.DeleteStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#displayStatement.
    def visitDisplayStatement(self, ctx:COBOL85Parser.DisplayStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#divideStatement.
    def visitDivideStatement(self, ctx:COBOL85Parser.DivideStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#evaluateStatement.
    def visitEvaluateStatement(self, ctx:COBOL85Parser.EvaluateStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#exitStatement.
    def visitExitStatement(self, ctx:COBOL85Parser.ExitStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#gobackStatement.
    def visitGobackStatement(self, ctx:COBOL85Parser.GobackStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#ifStatement.
    def visitIfStatement(self, ctx:COBOL85Parser.IfStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#initializeStatement.
    def visitInitializeStatement(self, ctx:COBOL85Parser.InitializeStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#inspectStatement.
    def visitInspectStatement(self, ctx:COBOL85Parser.InspectStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#moveStatement.
    def visitMoveStatement(self, ctx:COBOL85Parser.MoveStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#multiplyStatement.
    def visitMultiplyStatement(self, ctx:COBOL85Parser.MultiplyStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#openStatement.
    def visitOpenStatement(self, ctx:COBOL85Parser.OpenStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#performStatement.
    def visitPerformStatement(self, ctx:COBOL85Parser.PerformStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#readStatement.
    def visitReadStatement(self, ctx:COBOL85Parser.ReadStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#returnStatement.
    def visitReturnStatement(self, ctx:COBOL85Parser.ReturnStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#rewriteStatement.
    def visitRewriteStatement(self, ctx:COBOL85Parser.RewriteStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#searchStatement.
    def visitSearchStatement(self, ctx:COBOL85Parser.SearchStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#setStatement.
    def visitSetStatement(self, ctx:COBOL85Parser.SetStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#sortStatement.
    def visitSortStatement(self, ctx:COBOL85Parser.SortStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#startStatement.
    def visitStartStatement(self, ctx:COBOL85Parser.StartStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#stopStatement.
    def visitStopStatement(self, ctx:COBOL85Parser.StopStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#stringStatement.
    def visitStringStatement(self, ctx:COBOL85Parser.StringStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#subtractStatement.
    def visitSubtractStatement(self, ctx:COBOL85Parser.SubtractStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#unstringStatement.
    def visitUnstringStatement(self, ctx:COBOL85Parser.UnstringStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#writeStatement.
    def visitWriteStatement(self, ctx:COBOL85Parser.WriteStatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#nextSentence.
    def visitNextSentence(self, ctx:COBOL85Parser.NextSentenceContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#expression.
    def visitExpression(self, ctx:COBOL85Parser.ExpressionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#condition.
    def visitCondition(self, ctx:COBOL85Parser.ConditionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#relationalOperator.
    def visitRelationalOperator(self, ctx:COBOL85Parser.RelationalOperatorContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#identifier.
    def visitIdentifier(self, ctx:COBOL85Parser.IdentifierContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#literal.
    def visitLiteral(self, ctx:COBOL85Parser.LiteralContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#integerLiteral.
    def visitIntegerLiteral(self, ctx:COBOL85Parser.IntegerLiteralContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by COBOL85Parser#programEnd.
    def visitProgramEnd(self, ctx:COBOL85Parser.ProgramEndContext):
        return self.visitChildren(ctx)



del COBOL85Parser